# Windows PowerShell 5.1+ | Synchronisation du build GitHub vers le mod local CK3.
[CmdletBinding()]
param([string]$Ck3Root = (Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Paradox Interactive\Crusader Kings III'))
$ErrorActionPreference = 'Stop'
$repo = 'besbesbechir93-cyber/ck3-mod-base'
$branch = 'master'
$api = "https://api.github.com/repos/$repo"
$headers = @{ 'User-Agent' = 'Oumma-Local-Sync'; Accept = 'application/vnd.github+json' }
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$report = Join-Path $PSScriptRoot 'Sync_Oumma_report.txt'
$utf8 = New-Object System.Text.UTF8Encoding($false)
$stage = $null
function Log([string]$Message) {
    Write-Host $Message
    [IO.File]::AppendAllText($report, $Message + [Environment]::NewLine, $utf8)
}
function Api([string]$Suffix) { Invoke-RestMethod -Uri "$api/$Suffix" -Headers $headers }
function Field([string]$Content,[string]$Key) {
    $m = [regex]::Match($Content, ('(?m)^\s*'+[regex]::Escape($Key)+'\s*=\s*"([^"]+)"'))
    if ($m.Success) { return $m.Groups[1].Value }
    return ''
}
function SafePath([string]$Root,[string]$Rel) {
    $parts = $Rel -split '/'
    foreach ($p in $parts) {
        if (!$p -or $p -in @('.','..') -or $p -match '[<>:"\\|?*\x00-\x1f]' -or $p -match '[ .]$') { throw "Chemin Git non compatible Windows: $Rel" }
        if ($p -match '^(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\.|$)') { throw "Nom Windows reserve: $Rel" }
    }
    return Join-Path $Root ($parts -join '\')
}
function BlobHash([string]$Path) {
    $bytes = [IO.File]::ReadAllBytes($Path)
    $prefix = [Text.Encoding]::ASCII.GetBytes("blob $($bytes.LongLength)`0")
    $hash = [Security.Cryptography.SHA1]::Create()
    try {
        [void]$hash.TransformBlock($prefix,0,$prefix.Length,$prefix,0)
        [void]$hash.TransformFinalBlock($bytes,0,$bytes.Length)
        return ([BitConverter]::ToString($hash.Hash)).Replace('-','').ToLowerInvariant()
    } finally { $hash.Dispose() }
}
function RawUri([string]$Commit,[string]$Path) {
    $encoded = (($Path -split '/') | ForEach-Object { [Uri]::EscapeDataString($_) }) -join '/'
    return "https://raw.githubusercontent.com/$repo/$Commit/$encoded"
}
function AssertClosed {
    if (Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match '^(ck3|dowser|Paradox Launcher|ParadoxLauncher)$' }) { throw 'Fermer CK3 et son lanceur avant la synchronisation.' }
}
function AssertPlainDirectory([string]$Path) {
    if (Test-Path -LiteralPath $Path) {
        $obj = Get-Item -LiteralPath $Path -Force
        if (!$obj.PSIsContainer -or ($obj.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw "Dossier non standard (lien ou fichier): $Path" }
        $queue = New-Object System.Collections.Queue
        $queue.Enqueue($obj.FullName)
        while ($queue.Count -gt 0) {
            foreach ($child in Get-ChildItem -LiteralPath ($queue.Dequeue()) -Force) {
                if ($child.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Lien local non pris en charge: $($child.FullName)" }
                if ($child.PSIsContainer) { $queue.Enqueue($child.FullName) }
            }
        }
    }
}
function MatchFiles([string]$Root,$Manifest) {
    if (!(Test-Path -LiteralPath $Root -PathType Container)) { return $false }
    AssertPlainDirectory $Root
    foreach ($key in $Manifest.Keys) {
        $file = SafePath $Root $key
        if (!(Test-Path -LiteralPath $file -PathType Leaf) -or (BlobHash $file) -ne $Manifest[$key].sha) { return $false }
    }
    foreach ($file in Get-ChildItem -LiteralPath $Root -File -Recurse -Force) {
        $rel = $file.FullName.Substring($Root.TrimEnd('\').Length+1).Replace('\','/')
        if (!$Manifest.ContainsKey($rel) -and $rel -notin @('BUILD_INFO.txt','OUMMA_SOURCE.json')) { return $false }
    }
    return $true
}
try {
    [IO.File]::WriteAllText($report,'',$utf8)
    Log "OUMMA SYNC | $(Get-Date -Format o)"
    AssertClosed
    $Ck3Root = [IO.Path]::GetFullPath($Ck3Root)
    if (!(Test-Path -LiteralPath $Ck3Root -PathType Container)) { throw "Dossier CK3 absent: $Ck3Root. Utiliser -Ck3Root avec le bon chemin." }
    $modRoot = Join-Path $Ck3Root 'mod'
    if (!(Test-Path -LiteralPath $modRoot)) { New-Item -ItemType Directory -Path $modRoot | Out-Null }
    if ((Get-Item -LiteralPath $modRoot -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Le dossier mod est un lien: installation manuelle requise.' }
    Log "CK3_DATA=$Ck3Root"
    Log 'Lecture du commit GitHub et du manifeste de build...'
    $head = Api "commits/$branch"
    $commit = [string]$head.sha
    if ($commit -notmatch '^[0-9a-f]{40}$') { throw 'Commit GitHub invalide.' }
    $rootTree = Api "git/trees/$($head.commit.tree.sha)"
    $modTree = @($rootTree.tree | Where-Object { $_.path -eq 'mod' -and $_.type -eq 'tree' })
    if ($modTree.Count -ne 1) { throw 'Dossier source mod introuvable.' }
    $tree = Api "git/trees/$($modTree[0].sha)?recursive=1"
    if ($tree.truncated) { throw 'Arbre mod tronque: mise a jour annulee.' }
    $baseCommit = @(Api "commits?sha=$commit&path=base%2F.ck3-version.json&per_page=1")
    if ($baseCommit.Count -ne 1 -or $baseCommit[0].sha -notmatch '^[0-9a-f]{40}$') { throw 'Commit de base Vanilla introuvable.' }
    $base = [string]$baseCommit[0].sha
    $baseVersion = Invoke-RestMethod -Uri (RawUri $commit 'base/.ck3-version.json') -Headers $headers
    if ($baseVersion -is [string]) { $baseVersion = ConvertFrom-Json $baseVersion }
    $manifest = @{}
    # Reproduit build.sh: fichiers modifies dans base/game, puis priorite a mod/.
    if ($base -ne $commit) {
        $diff = Api "compare/$base...$commit"
        if ($diff.merge_base_commit.sha -ne $base -or $null -eq $diff.files -or @($diff.files).Count -ge 300) { throw 'Comparaison de base incomplete: mise a jour annulee.' }
        foreach ($f in $diff.files) {
            if ($f.filename -notlike 'base/game/*' -or $f.status -eq 'removed') { continue }
            $source = [string]$f.filename
            $encoded = (($source -split '/') | ForEach-Object { [Uri]::EscapeDataString($_) }) -join '/'
            $meta = Api "contents/${encoded}?ref=$commit"
            if ($meta.type -ne 'file' -or $meta.sha -notmatch '^[0-9a-f]{40}$') { throw "Override non pris en charge: $source" }
            $rel = $source.Substring('base/game/'.Length)
            $manifest[$rel] = @{ source=$source; sha=[string]$meta.sha }
        }
    }
    $modKeys = @{}
    foreach ($entry in $tree.tree) {
        if ($entry.type -eq 'tree') { continue }
        if ($entry.type -ne 'blob' -or $entry.mode -notin @('100644','100755') -or $entry.sha -notmatch '^[0-9a-f]{40}$') { throw "Entree Git non standard: $($entry.path)" }
        $rel = [string]$entry.path
        if ($modKeys.ContainsKey($rel)) { throw "Collision Windows: $rel" }
        $modKeys[$rel] = $true
        $manifest[$rel] = @{ source="mod/$rel"; sha=[string]$entry.sha }
    }
    if (!$manifest.ContainsKey('descriptor.mod') -or $manifest.Count -lt 2) { throw 'Build source incomplet.' }
    if ($manifest.ContainsKey('OUMMA_SOURCE.json')) { throw 'Nom de provenance reserve present dans le build.' }
    foreach ($k in $manifest.Keys) { [void](SafePath $modRoot $k) }
    $newDescriptor = [string](Invoke-WebRequest -UseBasicParsing -Uri (RawUri $commit 'mod/descriptor.mod') -Headers $headers).Content
    $name = Field $newDescriptor 'name'; $newVersion = Field $newDescriptor 'version'; $supported = Field $newDescriptor 'supported_version'
    if ($name -ne "Le Destin de l'Oumma" -or !$newVersion -or !$supported) { throw 'Descriptor GitHub inattendu.' }
    Log "GITHUB_VERSION=$newVersion | COMMIT=$commit | MOD_TREE=$($modTree[0].sha) | FILES=$($manifest.Count)"
    Log "TARGET_CK3=$($baseVersion.version) | SUPPORTED=$supported"
    # Reconnaissance par descriptor reel, pas par numero de version ou nom du dossier seul.
    $candidates = @()
    foreach ($d in Get-ChildItem -LiteralPath $modRoot -Directory -Force) {
        $desc = Join-Path $d.FullName 'descriptor.mod'
        if ((Test-Path -LiteralPath $desc -PathType Leaf) -and (Field ([IO.File]::ReadAllText($desc)) 'name') -eq $name) { $candidates += $d }
    }
    if ($candidates.Count -gt 1) { throw "Plusieurs installations Oumma: $($candidates.FullName -join '; '). Choisir une seule avant de relancer." }
    if ($candidates.Count -eq 1) {
        $target = $candidates[0].FullName
        $oldVersion = Field ([IO.File]::ReadAllText((Join-Path $target 'descriptor.mod'))) 'version'
    } else {
        $target = Join-Path $modRoot 'le-destin-de-l-oumma'
        if (Test-Path -LiteralPath $target) { throw "Dossier cible existant mais non identifie: $target" }
        $oldVersion = 'ABSENT'
    }
    AssertPlainDirectory $target
    $folder = Split-Path $target -Leaf
    $launcher = Join-Path $modRoot "$folder.mod"
    $matching = @()
    foreach ($f in Get-ChildItem -LiteralPath $modRoot -File -Filter '*.mod' -Force) {
        $txt = [IO.File]::ReadAllText($f.FullName)
        if ((Field $txt 'name') -ne $name) { continue }
        $p = Field $txt 'path'
        if (!$p -or (Field $txt 'remote_file_id')) { throw "Descriptor externe/Workshop detecte: $($f.Name)" }
        if (![IO.Path]::IsPathRooted($p)) { $p = Join-Path $Ck3Root $p }
        if ([IO.Path]::GetFullPath($p).TrimEnd('\') -ne $target.TrimEnd('\')) { throw "Autre chemin Oumma configure: $($f.FullName) -> $p" }
        $matching += $f
    }
    if ($matching.Count -gt 1) { throw 'Plusieurs descriptions de lanceur Oumma: resoudre le doublon.' }
    if ($matching.Count -eq 1) { $launcher = $matching[0].FullName }
    elseif (Test-Path -LiteralPath $launcher) { throw "Descriptor lanceur occupe: $launcher" }
    if ((Test-Path -LiteralPath $launcher) -and ((Get-Item -LiteralPath $launcher -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Descriptor lanceur lie: operation annulee.' }
    Log "LOCAL_VERSION=$oldVersion | PATH=$target"
    $expectedLauncher = $newDescriptor.TrimEnd() + "`npath=`"mod/$folder`"`n"
    $sameFiles = MatchFiles $target $manifest
    $sameLauncher = (Test-Path -LiteralPath $launcher -PathType Leaf) -and (([IO.File]::ReadAllText($launcher) -replace '\r\n',"`n").Trim() -eq ($expectedLauncher -replace '\r\n',"`n").Trim())
    if ($sameFiles -and $sameLauncher) {
        Log 'RESULT=ALREADY_CURRENT | Tous les fichiers correspondent au commit GitHub.'
        exit 0
    }
    Log 'Differences detectees: preparation et verification des fichiers avant remplacement.'
    $stamp = (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [Guid]::NewGuid().ToString('N').Substring(0,6)
    $backup = Join-Path $Ck3Root "oumma_test_backups\$stamp"
    $stage = Join-Path $Ck3Root "oumma_sync_stage_$stamp"
    New-Item -ItemType Directory -Path $stage | Out-Null
    foreach ($k in ($manifest.Keys | Sort-Object)) {
        $dest = SafePath $stage $k
        New-Item -ItemType Directory -Path (Split-Path $dest -Parent) -Force | Out-Null
        # Reutiliser les fichiers locaux deja identiques pour limiter le telechargement.
        $local = SafePath $target $k
        if ((Test-Path -LiteralPath $local -PathType Leaf) -and (BlobHash $local) -eq $manifest[$k].sha) { Copy-Item -LiteralPath $local -Destination $dest }
        else { Invoke-WebRequest -UseBasicParsing -Uri (RawUri $commit $manifest[$k].source) -Headers $headers -OutFile $dest }
        if ((BlobHash $dest) -ne $manifest[$k].sha) { throw "Hash Git incorrect: $k" }
    }
    if (!(MatchFiles $stage $manifest)) { throw 'Verification du build prepare echouee.' }
    $stagedDescriptor = [IO.File]::ReadAllText((Join-Path $stage 'descriptor.mod'))
    if ((Field $stagedDescriptor 'version') -ne $newVersion) { throw 'Version du build prepare incoherente.' }
    $expectedLauncher = $stagedDescriptor.TrimEnd() + "`npath=`"mod/$folder`"`n"
    $provenance = @{ repository=$repo; branch=$branch; commit=$commit; mod_tree=$modTree[0].sha; version=$newVersion; target_ck3=$baseVersion.version; files=$manifest.Count; verified=(Get-Date -Format o) } | ConvertTo-Json
    [IO.File]::WriteAllText((Join-Path $stage 'OUMMA_SOURCE.json'),$provenance,$utf8)
    AssertClosed
    New-Item -ItemType Directory -Path $backup | Out-Null
    $oldMoved = $false; $launcherSaved = $false; $newMoved = $false
    try {
        if (Test-Path -LiteralPath $launcher) { Copy-Item -LiteralPath $launcher -Destination (Join-Path $backup 'launcher.mod'); $launcherSaved = $true }
        if (Test-Path -LiteralPath (Join-Path $Ck3Root 'logs')) { Copy-Item -LiteralPath (Join-Path $Ck3Root 'logs') -Destination (Join-Path $backup 'logs') -Recurse }
        if (Test-Path -LiteralPath $target) { Move-Item -LiteralPath $target -Destination (Join-Path $backup 'previous_mod'); $oldMoved = $true }
        Move-Item -LiteralPath $stage -Destination $target; $newMoved = $true
        [IO.File]::WriteAllText($launcher,$expectedLauncher,$utf8)
        if (!(MatchFiles $target $manifest)) { throw 'Verification post-installation echouee.' }
        if ([IO.File]::ReadAllText($launcher) -ne $expectedLauncher) { throw 'Verification du descriptor lanceur echouee.' }
    } catch {
        $originalError = $_
        if ($newMoved -and (Test-Path -LiteralPath $target)) { Move-Item -LiteralPath $target -Destination (Join-Path $backup 'failed_new_mod') }
        if ($oldMoved -and !(Test-Path -LiteralPath $target)) { Move-Item -LiteralPath (Join-Path $backup 'previous_mod') -Destination $target }
        if ($launcherSaved) { Copy-Item -LiteralPath (Join-Path $backup 'launcher.mod') -Destination $launcher -Force }
        elseif (Test-Path -LiteralPath $launcher) { Remove-Item -LiteralPath $launcher -Force }
        throw $originalError
    }
    Log "BACKUP=$backup"
    Log "RESULT=UPDATED | $oldVersion -> $newVersion | $($manifest.Count) fichiers verifies par hash Git."
    Log 'Fichiers sur disque seulement: confirmer ensuite le chargement dans CK3.'
    exit 0
} catch {
    Log "RESULT=ERROR | $($_.Exception.Message)"
    exit 1
} finally {
    if ($stage -and (Test-Path -LiteralPath $stage)) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
