<?php
// Classement basket : victoire = 2 points, defaite = 1 point (pas de match nul au basket).
// Tri : points, puis difference de paniers, puis nom de l'equipe.
class Classement
{
    public static function calculer(array $matchs): array
    {
        $equipes = [];
        foreach ($matchs as $m) {
            foreach ([$m['dom'], $m['ext']] as $nom) {
                if (!isset($equipes[$nom])) {
                    $equipes[$nom] = ['nom' => $nom, 'j' => 0, 'v' => 0, 'pts' => 0, 'diff' => 0, 'pm' => 0, 'pe' => 0];
                }
            }
            $equipes[$m['dom']]['j']++;
            $equipes[$m['ext']]['j']++;
            $equipes[$m['dom']]['pm'] += $m['sd'];
            $equipes[$m['dom']]['pe'] += $m['se'];
            $equipes[$m['ext']]['pm'] += $m['se'];
            $equipes[$m['ext']]['pe'] += $m['sd'];
            $equipes[$m['dom']]['diff'] += $m['sd'] - $m['se'];
            $equipes[$m['ext']]['diff'] += $m['se'] - $m['sd'];
            if ($m['sd'] > $m['se']) {
                $gagnant = $m['dom'];
                $perdant = $m['ext'];
            } else {
                $gagnant = $m['ext'];
                $perdant = $m['dom'];
            }
            $equipes[$gagnant]['v']++;
            $equipes[$gagnant]['pts'] += 2;
            $equipes[$perdant]['pts'] += 1;
        }
        $liste = array_values($equipes);
        usort($liste, function ($a, $b) {
            return [$b['pts'], $b['diff'], $a['nom']] <=> [$a['pts'], $a['diff'], $b['nom']];
        });
        return $liste;
    }

    // Verifie un match recu du formulaire ; retourne la liste des erreurs (vide si tout va bien).
    public static function erreurs_match(array $m): array
    {
        $erreurs = [];
        foreach (['dom', 'ext'] as $cle) {
            if (!isset($m[$cle]) || trim((string) $m[$cle]) === '') {
                $erreurs[] = "equipe '$cle' manquante";
            }
        }
        if (isset($m['dom'], $m['ext']) && trim((string) $m['dom']) === trim((string) $m['ext'])) {
            $erreurs[] = 'une equipe ne peut pas jouer contre elle-meme';
        }
        foreach (['sd', 'se'] as $cle) {
            if (!isset($m[$cle]) || !is_numeric($m[$cle]) || (int) $m[$cle] < 0 || (int) $m[$cle] != $m[$cle]) {
                $erreurs[] = "score '$cle' invalide (entier positif attendu)";
            }
        }
        if (!$erreurs && (int) $m['sd'] === (int) $m['se']) {
            $erreurs[] = 'match nul impossible au basket';
        }
        return $erreurs;
    }
}