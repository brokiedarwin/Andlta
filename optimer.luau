local function checkthisinstance(ins)
    if ins:IsA("BillboardGui") or ins:IsA("SurfaceGui") or ins:IsA("HighLights") or ins:IsA("Beam") then
        ins.Enabled = false
        ins:GetPropertyChangedSignal("Enabled"):Connect(function()
            ins.Enabled = false
        end)
    end
    if ins:IsA("MeshPart") then
        ins.TextureID = ""
        ins:GetPropertyChangedSignal("TextureID"):Connect(function()
            ins.TextureID = ""
        end)
    end
    if ins:IsA("BasePart") then
        ins.MaterialVariant = ""
        ins.Reflectance = 0
        ins:GetPropertyChangedSignal("Reflectance"):Connect(function()
            ins.Reflectance = 0
        end)
        ins:GetPropertyChangedSignal("MaterialVariant"):Connect(function()
            ins.MaterialVariant = ""
        end)
    end
end
game:GetService("Lighting").GlobalShadows = false
game:GetService("Lighting"):GetPropertyChangedSignal("GlobalShadows"):Connect(function()
    game:GetService("Lighting").GlobalShadows = false
end)
for _,ins in pairs(game:GetDescendants()) do
    checkthisinstance(ins)
end
game.DescendantAdded(checkthisinstance)