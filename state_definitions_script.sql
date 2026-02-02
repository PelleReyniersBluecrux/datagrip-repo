SELECT
    m.Name AS MissionName,
    m.Id AS MissionId,
    mct.Id AS StateDefinitionId,
    mct.Identifier AS StateDefinitionIdentifier
FROM
    SI.Missions m
JOIN
    SI.StateDefinitions mct ON m.Id = mct.MissionId
WHERE
    m.Name = ?;