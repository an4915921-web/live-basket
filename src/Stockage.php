<?php
// Lecture et ecriture des matchs dans un fichier JSON (data/matchs.json).
require_once __DIR__ . '/config.php';

class Stockage
{
    public static function fichier(): string
    {
        return dossier_donnees() . '/matchs.json';
    }

    public static function lire(): array
    {
        $fichier = self::fichier();
        if (!is_file($fichier)) {
            return [];
        }
        $donnees = json_decode((string) file_get_contents($fichier), true);
        return is_array($donnees) ? $donnees : [];
    }

    public static function ajouter(array $match): void
    {
        $matchs = self::lire();
        $matchs[] = [
            'dom' => trim((string) $match['dom']),
            'ext' => trim((string) $match['ext']),
            'sd'  => (int) $match['sd'],
            'se'  => (int) $match['se'],
        ];
        $json = json_encode($matchs, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);
        if (file_put_contents(self::fichier(), $json . "\n", LOCK_EX) === false) {
            throw new RuntimeException('ecriture impossible dans ' . self::fichier());
        }
    }
}
