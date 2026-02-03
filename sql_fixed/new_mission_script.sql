SELECT
    m.Name AS MissionName,
    m.Id AS MissionId
FROM
    SI.Missions m
WHERE
    m.Name = ?;