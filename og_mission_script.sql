SELECT
    m.Name AS MissionName,
    m.Id AS MissionId,
    mct.ColumnTemplateId
FROM
    SI.Missions m
JOIN
    SI.MissionColumnTemplates mct ON m.Id = mct.MissionId
WHERE
    m.Name = ?
    AND mct.IsDeleted = 0;