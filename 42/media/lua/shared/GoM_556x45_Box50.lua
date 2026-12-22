-- OnTest filters for scripts/GoM_556x45_Box50.txt.
-- Stops GoM's 20-round open and pack recipes from accepting 5.56.
-- Every other caliber (including .223) passes through unchanged.
GoM556Box50 = GoM556Box50 or {}

local boxes = {
    ["MarzGuns.556x45_Box"] = true,
    ["MarzGuns.556x45_Box_HollowPoint"] = true,
    ["MarzGuns.556x45_Box_ArmorPiercing"] = true,
    ["MarzGuns.556x45_Box_Subsonic"] = true,
    ["MarzGuns.556x45_Box_Overpressured"] = true,
}

local rounds = {
    ["SWMG.556x45_Bullet"] = true,
    ["SWMG.556x45_Bullet_HollowPoint"] = true,
    ["SWMG.556x45_Bullet_ArmorPiercing"] = true,
    ["SWMG.556x45_Bullet_Subsonic"] = true,
    ["SWMG.556x45_Bullet_Overpressured"] = true,
}

function GoM556Box50.notBox(item, character)
    return not boxes[item:getFullType()]
end

function GoM556Box50.notRound(item, character)
    return not rounds[item:getFullType()]
end
