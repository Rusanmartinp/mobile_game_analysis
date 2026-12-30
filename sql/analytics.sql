SELECT COUNT(*) AS players,
       ROUND(AVG(sum_gamerounds)::numeric, 2) AS avg_game_rounds,
       ROUND(AVG(retention_1::int)::numeric, 4) AS retention_d1,
       ROUND(AVG(retention_7::int)::numeric, 4) AS retention_d7
FROM players;

SELECT version, COUNT(*) AS players,
       ROUND(AVG(retention_1::int)::numeric, 4) AS retention_d1,
       ROUND(AVG(retention_7::int)::numeric, 4) AS retention_d7,
       ROUND(AVG(sum_gamerounds)::numeric, 2) AS avg_game_rounds
FROM players
GROUP BY version
ORDER BY version;
