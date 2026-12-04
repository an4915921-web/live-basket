<?php
// Configuration lue dans les variables d'environnement (avec des valeurs par defaut).
// Docker : -e ADMIN_TOKEN=... ; GitHub Actions : env: / secrets.
function config(string $cle, string $defaut = ''): string
{
    $valeur = getenv($cle);
    return ($valeur === false || $valeur === '') ? $defaut : $valeur;
}

function dossier_donnees(): string
{
    return rtrim(config('DATA_DIR', __DIR__ . '/../data'), '/\\');
}
