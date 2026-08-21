<#
    Deploiement de Hermes Decouverte.

    Trois sauts, volontairement dans le meme script : un deploiement en
    plusieurs commandes dont une manuelle est un deploiement fait a moitie un
    soir sur deux (ADR 0004).

      Saut 1  depot -> profil Hermes du poste  (%LOCALAPPDATA%\hermes\skills)
              C'est ce profil que hermes-sync publie vers le NAS. La tache
              planifiee de synchronisation s'en charge ensuite toute seule ;
              ce script ne l'appelle pas.

      Saut 2  depot -> NAS par scp             (data/decouverte/)
              La configuration seulement. L'etat (catalogue, envois) reste
              sur le NAS et ne redescend jamais.

      Saut 3  scripts d'execution + jobs du cron natif        (ADR 0009)
              scripts/*.py -> data/scripts/, puis le bloc `execution` de
              chaque domaine devient un job, plus le job unique qui poste
              les envois. Idempotent : un job deja present n'est pas recree.

    L'utilisateur SSH `arnaud` est uid 1000 / gid 100, ce qui coincide avec
    l'uid du conteneur : les fichiers deposes sont directement lisibles par
    Hermes, sans chown.

    Pas d'accent dans ce fichier : PowerShell 5.1 lit l'UTF-8 sans BOM comme
    de l'ANSI et les abimerait.

    Usage :
      .\deployer.ps1                  les trois sauts
      .\deployer.ps1 -SkillsSeulement
      .\deployer.ps1 -ConfigSeulement
      .\deployer.ps1 -Simulation      montre sans rien ecrire
      .\deployer.ps1 -Rapatrier       descend les catalogues du NAS, pour le bilan
#>

[CmdletBinding()]
param(
    [switch]$SkillsSeulement,
    [switch]$ConfigSeulement,
    [switch]$Simulation,
    [switch]$Rapatrier
)

$ErrorActionPreference = 'Stop'

# --- Reperes -----------------------------------------------------------------
$Depot       = Split-Path $PSScriptRoot -Parent
$ProfilLocal = Join-Path $env:LOCALAPPDATA 'hermes'
$NasAlias    = 'nas-hermes'          # declare dans %USERPROFILE%\.ssh\config
$NasPort     = 222
# L'alias ne declare PAS d'IdentityFile : sans -i, ssh essaie les cles par
# defaut, echoue, bascule sur le mot de passe et RESTE BLOQUE a attendre une
# saisie que personne ne fera (constate au premier lancement reel).
# BatchMode=yes garantit qu'un probleme d'authentification echoue vite au lieu
# de suspendre le deploiement.
$NasKey      = Join-Path $env:USERPROFILE '.ssh\id_ed25519_qnap'
$SshOpts     = @('-i', $NasKey, '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10')
$NasData     = '/share/CACHEDEV1_DATA/Container/hermes/data'
$NasDecouv   = "$NasData/decouverte"
$NasLocalBin = "$NasData/local/bin"     # user-owned, jamais distribue
$NasScripts  = "$NasData/scripts"       # la ou le cron natif resout un --script
# Chemins vus DEPUIS LE CONTENEUR : /opt/data y est le montage de $NasData.
# Les chemins hotes ci-dessus servent a scp ; ceux-ci a docker exec. Confondre
# les deux donne un "No such file or directory" sur un fichier pourtant depose.
$ConteneurLocalBin = '/opt/data/local/bin'
# `docker` n'est pas dans le PATH du shell SSH de QTS.
$NasDocker   = '/share/CACHEDEV1_DATA/.qpkg/container-station/bin/docker'

function Etape([string]$texte) { Write-Host "`n== $texte" -ForegroundColor Cyan }
function Info ([string]$texte) { Write-Host "   $texte" }
function Souci([string]$texte) { Write-Host "   $texte" -ForegroundColor Yellow }

if ($Simulation) { Souci 'SIMULATION - rien ne sera ecrit.' }

# --- Saut 1 : depot -> profil Hermes du poste --------------------------------
function Deployer-Skills {
    Etape 'Saut 1 - skills vers le profil Hermes du poste'

    $src = Join-Path $Depot 'skills\decouverte'
    $dst = Join-Path $ProfilLocal 'skills\decouverte'

    if (-not (Test-Path $src)) { throw "Source introuvable : $src" }
    if (-not (Test-Path $ProfilLocal)) { throw "Profil Hermes introuvable : $ProfilLocal" }

    Get-ChildItem $src -Directory | ForEach-Object {
        Info "skill : $($_.Name)"
    }

    if ($Simulation) { Info "-> $dst (simule)"; return }

    # Echange atomique : la destination existe A TOUT INSTANT, soit dans son
    # ancien etat, soit dans le nouveau. Un rm suivi d'un cp laisserait une
    # fenetre ou hermes-sync verrait les skills disparues.
    $tmp = "$dst.tmp"
    $old = "$dst.old"
    Remove-Item $tmp, $old -Recurse -Force -EA SilentlyContinue
    Copy-Item $src $tmp -Recurse -Force
    if (Test-Path $dst) { Move-Item $dst $old }
    Move-Item $tmp $dst
    Remove-Item $old -Recurse -Force -EA SilentlyContinue

    Info "-> $dst"
    Souci 'hermes-sync publiera ces skills vers le NAS a sa prochaine passe.'
}

# --- Saut 1 bis : la meme configuration, cote poste ---------------------------
# La skill resout sa racine a l'execution (ADR 0010) : sur le poste elle
# travaille sous %LOCALAPPDATA%\hermes, en REGIME ESSAI - elle produit un envoi
# mais n'ecrit pas dans le catalogue. Sans cette copie, un appel depuis le poste
# ne trouverait aucune configuration et s'arreterait.
function Deployer-ConfigLocale {
    Etape 'Saut 1 bis - configuration vers le profil Hermes du poste'

    $config = Join-Path $Depot 'config'
    $dst    = Join-Path $ProfilLocal 'decouverte'

    $domaines = Get-ChildItem (Join-Path $config 'domaines') -Filter '*.yaml' |
                ForEach-Object { $_.BaseName }
    Info ("domaines : " + ($domaines -join ', '))

    if ($Simulation) { Info "-> $dst (simule)"; return }

    $aCreer = @(
        (Join-Path $dst 'familles'),
        (Join-Path $dst 'domaines'),
        (Join-Path $ProfilLocal 'out\decouverte')
    )
    $aCreer += $domaines | ForEach-Object { Join-Path $dst $_ }
    foreach ($d in $aCreer) {
        if (-not (Test-Path $d)) { New-Item -ItemType Directory -Path $d -Force | Out-Null }
    }

    Copy-Item (Join-Path $config 'profil.yaml')   $dst -Force
    Copy-Item (Join-Path $config 'familles\*')    (Join-Path $dst 'familles') -Force
    Copy-Item (Join-Path $config 'domaines\*')    (Join-Path $dst 'domaines') -Force

    Info "-> $dst"
}

# --- Saut 2 : depot -> NAS ----------------------------------------------------
function Deployer-Config {
    Etape 'Saut 2 - configuration vers le NAS'

    $config = Join-Path $Depot 'config'
    if (-not (Test-Path $config)) { throw "Configuration introuvable : $config" }

    # Un repertoire d'etat par domaine, plus le repertoire de sortie. Crees
    # ici parce que l'agent n'a pas a fabriquer d'arborescence : il ecrit dans
    # des chemins qui existent, sinon il echoue et le dit.
    $domaines = Get-ChildItem (Join-Path $config 'domaines') -Filter '*.yaml' |
                ForEach-Object { $_.BaseName }
    if (-not $domaines) { throw 'Aucun domaine dans config/domaines/.' }
    Info ("domaines : " + ($domaines -join ', '))

    $aCreer = @("$NasDecouv/familles", "$NasDecouv/domaines", "$NasData/out/decouverte")
    $aCreer += $domaines | ForEach-Object { "$NasDecouv/$_" }
    $mkdir = 'mkdir -p ' + (($aCreer | ForEach-Object { "'$_'" }) -join ' ')

    if ($Simulation) {
        Info "ssh : $mkdir"
        Info "scp : config/profil.yaml, familles/*, domaines/* -> $NasDecouv/"
        return
    }

    & ssh @SshOpts -p $NasPort $NasAlias $mkdir
    if ($LASTEXITCODE -ne 0) { throw "Creation des repertoires echouee (code $LASTEXITCODE)." }

    & scp @SshOpts -P $NasPort (Join-Path $config 'profil.yaml') "${NasAlias}:$NasDecouv/"
    if ($LASTEXITCODE -ne 0) { throw "Envoi de profil.yaml echoue (code $LASTEXITCODE)." }

    & scp @SshOpts -P $NasPort -r (Join-Path $config 'familles\*') "${NasAlias}:$NasDecouv/familles/"
    if ($LASTEXITCODE -ne 0) { throw "Envoi des familles echoue (code $LASTEXITCODE)." }

    & scp @SshOpts -P $NasPort -r (Join-Path $config 'domaines\*') "${NasAlias}:$NasDecouv/domaines/"
    if ($LASTEXITCODE -ne 0) { throw "Envoi des domaines echoue (code $LASTEXITCODE)." }

    Info "-> $NasDecouv/"
}

# --- Saut 3 : materialiser les jobs du cron natif -----------------------------
# `decouverte-setup` ecrit le bloc `execution` du domaine ; c'est ici qu'il
# devient un job (ADR 0009). Le YAML reste la source de verite, le deployeur
# applique.
#
# Le travail est fait par un script Python execute DANS le conteneur, et non
# par une commande ssh : un prompt maitre contient des apostrophes et des
# accents, et le faire traverser ssh -> docker exec -> hermes en shell demande
# un echappement a trois etages qui casse au premier apostrophe.
function Deployer-Jobs {
    Etape 'Saut 3 - jobs du cron natif sur le NAS'

    $script = Join-Path $Depot 'deploiement\creer-jobs.py'
    if (-not (Test-Path $script)) { throw "Script introuvable : $script" }

    # Les scripts d'execution vont dans data/scripts/ : c'est la que le cron
    # natif resout un `--script`.
    $runtime = Join-Path $Depot 'scripts\*.py'

    if ($Simulation) {
        Info "scp : scripts/*.py -> $NasScripts/"
        Info "scp : creer-jobs.py -> $NasLocalBin/"
        Info "docker exec : python3 $ConteneurLocalBin/creer-jobs.py"
        return
    }

    & ssh @SshOpts -p $NasPort $NasAlias "mkdir -p '$NasLocalBin' '$NasScripts'"
    if ($LASTEXITCODE -ne 0) { throw "Creation des repertoires echouee." }

    & scp @SshOpts -P $NasPort $runtime "${NasAlias}:$NasScripts/"
    if ($LASTEXITCODE -ne 0) { throw "Envoi des scripts d'execution echoue." }

    & scp @SshOpts -P $NasPort $script "${NasAlias}:$NasLocalBin/"
    if ($LASTEXITCODE -ne 0) { throw "Envoi de creer-jobs.py echoue." }

    # -u 1000:100 est OBLIGATOIRE : en root, les fichiers ecrits dans /opt/data
    # appartiennent a admin et deviennent inaccessibles au service.
    & ssh @SshOpts -p $NasPort $NasAlias `
        "$NasDocker exec -u 1000:100 hermes python3 $ConteneurLocalBin/creer-jobs.py"
    if ($LASTEXITCODE -ne 0) { throw "Creation des jobs echouee (code $LASTEXITCODE)." }
}

# --- Rapatriement : NAS -> depot, en LECTURE SEULE ----------------------------
# `decouverte-bilan` doit lire les catalogues, qui vivent sur le NAS, alors
# qu'il ecrit la configuration, qui vit ici. Cette copie de travail comble
# l'ecart. Elle ne remonte JAMAIS : la seule vraie version est celle du NAS,
# editee par Arnaud (ADR 0004). etat-nas/ est hors depot.
function Rapatrier-Catalogues {
    Etape 'Rapatriement des catalogues du NAS (lecture seule)'

    $dst = Join-Path $Depot 'etat-nas'

    $domaines = Get-ChildItem (Join-Path $Depot 'config\domaines') -Filter '*.yaml' |
                ForEach-Object { $_.BaseName }
    if (-not $domaines) { throw 'Aucun domaine dans config/domaines/.' }

    if ($Simulation) {
        Info ("scp : " + ($domaines -join ', ') + " -> etat-nas/ (simule)")
        return
    }

    $trouves = 0
    foreach ($d in $domaines) {
        $cible = Join-Path $dst $d
        if (-not (Test-Path $cible)) { New-Item -ItemType Directory -Path $cible -Force | Out-Null }

        # Un domaine encore sans catalogue est normal : aucun run n'a tourne.
        # ErrorActionPreference vaut 'Stop' en tete de script, et PowerShell 5.1
        # transforme alors le moindre message sur stderr d'un exe natif en
        # exception -- ici, l'absence attendue du fichier ferait echouer tout le
        # rapatriement. On repasse en 'Continue' le temps de l'appel.
        $avant = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        & scp @SshOpts -P $NasPort "${NasAlias}:$NasDecouv/$d/catalogue.tsv" "$cible\" 2>$null
        $code = $LASTEXITCODE
        $ErrorActionPreference = $avant

        if ($code -eq 0) {
            $lignes = (Get-Content (Join-Path $cible 'catalogue.tsv') |
                       Where-Object { $_ -and -not $_.StartsWith('#') }).Count - 1
            Info "$d : $lignes ligne(s)"
            $trouves++
        } else {
            Souci "$d : pas encore de catalogue sur le NAS"
        }
    }

    Info "-> $dst"
    if ($trouves -eq 0) { Souci 'Rien a rapatrier : aucun run n''a encore ecrit.' }
}

# --- Controle ----------------------------------------------------------------
function Controler {
    Etape 'Controle'
    if ($Simulation) { Info 'simule'; return }
    & ssh @SshOpts -p $NasPort $NasAlias "ls -la '$NasDecouv' '$NasDecouv/domaines'"
}

# --- Deroule ------------------------------------------------------------------
if ($Rapatrier) {
    Rapatrier-Catalogues
} else {
    if (-not $ConfigSeulement) { Deployer-Skills }
    if (-not $SkillsSeulement) { Deployer-ConfigLocale; Deployer-Config; Deployer-Jobs; Controler }
}

Etape 'Termine'

# Sortie explicite : sans elle, le script rend le dernier $LASTEXITCODE, qui
# peut valoir 1 apres un scp volontairement tolere. Une erreur reelle passe par
# `throw`, qui sort en non-zero de toute facon.
exit 0
