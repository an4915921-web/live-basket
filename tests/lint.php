<?php
// Verifie la syntaxe de tous les fichiers .php du projet (equivalent de "php -l" sur chaque fichier).
// Fonctionne partout : PowerShell, Ubuntu, GitHub Actions.   php tests/lint.php
$racine = dirname(__DIR__);
$erreurs = 0;
$compte = 0;
foreach (['src', 'public', 'tests'] as $dossier) {
    $it = new RecursiveIteratorIterator(new RecursiveDirectoryIterator("$racine/$dossier", FilesystemIterator::SKIP_DOTS));
    foreach ($it as $fichier) {
        if ($fichier->getExtension() !== 'php') {
            continue;
        }
        $compte++;
        $sortie = [];
        exec(escapeshellarg(PHP_BINARY) . ' -l ' . escapeshellarg($fichier->getPathname()) . ' 2>&1', $sortie, $code);
        $nom = ltrim(str_replace([$racine, '\\'], ['', '/'], $fichier->getPathname()), '/');
        if ($code === 0) {
            echo "[ OK ] $nom\n";
        } else {
            $erreurs++;
            echo "[ECHEC] $nom\n    | " . implode("\n    | ", $sortie) . "\n";
        }
    }
}
echo "----\n$compte fichier(s) verifie(s), $erreurs erreur(s)\n";
exit($erreurs > 0 ? 1 : 0);
