-- Cloud smoke test for the Roblox Studio renderer.
-- Builds a small scene using the real Roblox engine and writes a clear success marker.

local Workspace = game:GetService("Workspace")

local old = Workspace:FindFirstChild("CloudRenderSmokeTest")
if old then
    old:Destroy()
end

local scene = Instance.new("Folder")
scene.Name = "CloudRenderSmokeTest"
scene.Parent = Workspace

local function block(name, size, position, color, material)
    local part = Instance.new("Part")
    part.Name = name
    part.Size = size
    part.Position = position
    part.Color = color
    part.Material = material or Enum.Material.SmoothPlastic
    part.Anchored = true
    part.TopSurface = Enum.SurfaceType.Smooth
    part.BottomSurface = Enum.SurfaceType.Smooth
    part.Parent = scene
    return part
end

block("Ground", Vector3.new(80, 1, 80), Vector3.new(0, -0.5, 0), Color3.fromRGB(28, 35, 54), Enum.Material.Slate)
block("HeroTorso", Vector3.new(2, 2.5, 1), Vector3.new(-3, 2, 0), Color3.fromRGB(20, 190, 190))
block("HeroHead", Vector3.new(1.7, 1.7, 1.7), Vector3.new(-3, 4.1, 0), Color3.fromRGB(245, 190, 145))
block("FriendTorso", Vector3.new(2, 2.5, 1), Vector3.new(3, 2, 0), Color3.fromRGB(245, 115, 55))
block("FriendHead", Vector3.new(1.7, 1.7, 1.7), Vector3.new(3, 4.1, 0), Color3.fromRGB(245, 190, 145))
block("Backdrop", Vector3.new(80, 25, 1), Vector3.new(0, 12, 20), Color3.fromRGB(22, 35, 75))

local light = Instance.new("PointLight")
light.Name = "SceneKeyLight"
light.Brightness = 3
light.Range = 35
light.Color = Color3.fromRGB(125, 190, 255)
light.Parent = scene:FindFirstChild("HeroHead")

print("ROBLOX_CLOUD_SMOKE_TEST_OK")
print("Created scene objects:", #scene:GetChildren())
