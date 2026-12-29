-- ============================================================================
--   SUGAR CLOUD : Cotton Candy Land  (version 2, one Unity bundle)
--
--   KNOBS - change a number, save, restart the song. No rebuild needed.
--   1.0 is the designed value. Range 0 to 4.95, in steps of 0.05.
-- ============================================================================
SUNLIGHT   = 1.0   -- overall brightness (0.8 = softer on the eyes, 1.2 = brighter)
DANCE      = 1.0   -- how hard the bears, lollipops and trees move to the music (0 = calm)
COLOUR     = 1.0   -- colour strength (0.8 = more pastel, 1.2 = more vivid)
VISIBILITY = 260   -- sugar haze: lower is dreamier (120), higher is crisper (500)
FAR_GREEN  = 0.5   -- how bright the green orbs are while still far away (0.5 = same as up close, lower = darker, 1 = the game's own lime)

-----------------------------------------
--  knob plumbing: the arena's shaders --
--  read these through the fog settings--
-----------------------------------------
function knob(v, lo)
	v = math.floor(v * 20 + 0.5)
	if v < lo then v = lo end
	if v > 99 then v = 99 end
	return v
end
-- the game shows far-away orbs at full brightness; a filter in the bundle darkens the green ones by this much
farGreen = math.floor(math.max(0, math.min(FAR_GREEN, 0.99)) * 255 + 0.5)
packedKnobs = knob(SUNLIGHT, 4) + 100 * knob(DANCE, 0) + 10000 * knob(COLOUR, 1)

-- deep orbs stand out from the pastel scenery: dark green, deep red, dark purple
-- (first set was {28, 150, 255, 255}, {255, 52, 110, 255}, {140, 48, 240, 255})
candyColors = { {0, 85, 30, 255}, {205, 0, 10, 255}, {70, 0, 130, 255} }
SetOrbColors(candyColors)
SetShieldColors(candyColors)
SetSparkColors(candyColors)

SetSkybox{
	skysphere = "sugar_sky.png",
	emissionmap = "sugar_sky.png",
	color = {255, 255, 255},
	sphererot = {0, 0, 0}
}

-- light for the game's own shields and orbs (the arena lights itself in its shaders)
CreateLight{
	type = "directional",
	range = 400,
	intensity = 1.0 * SUNLIGHT,
	shadows = {type = "none"},
	transform = {position = {0, 0, 0}, rotation = {30, -130, 0}},
	color = {255, 236, 214}
}
CreateLight{
	type = "directional",
	range = 400,
	intensity = 0.5 * SUNLIGHT,
	shadows = {type = "none"},
	transform = {position = {0, 0, 0}, rotation = {35, 20, 0}},
	color = {236, 222, 255}
}

-----------------------------------------
--  the whole arena: one Unity bundle  --
-----------------------------------------
CreateObject{
	name = "sugar_arena",
	active = true,
	visible = true,
	gameobject = {
		assetBundle = "sugarcloud.unity3d",
		prefabKeepExistingMaterial = true,
		layer = 13,
		transform = {pos = {x = 0, y = 0, z = 0}, rot = {x = 0, y = 0, z = 0}, scale = {x = 1, y = 1, z = 1}}
	}
}

-----------------------------------------
--            create orbs              --
-----------------------------------------
CreateObject{
	name = "FaceBlock",
	active = true,
	visible = false,
	shadowcaster = true,
	shadowreceiver = false,
	layer = 0,
	gameobject = {
		pos = {x = 0, y = -22, z = 0},
		mesh = "DuckTriangle1.obj",
		shadowcaster = true,
		shadowreceiver = false,
		layer = 0,
		shader = "Standard",
		shadersettings = {
			maxRimDist = 8.71,
			maxRimBrightness = 1,
			_Metallic = 0,
			_Glossiness = 0.79
		},
		shadercolors = {
			_Color = {r = 255, g = 255, b = 255},
			_RimColor = {r = 255, g = 255, b = 255},
			_EmissionColor = {255, 255, 255, 255}
		},
		texture = "White.png",
		scale = {x = 1, y = 1, z = 1}
	}
}

CreateObject{
	name = "Meteor",
	active = true,
	visible = false,
	shadowcaster = true,
	shadowreceiver = false,
	layer = 0,
	gameobject = {
		pos = {x = 0, y = 0, z = 0},
		mesh = "Sphere_32x16.obj",
		shadowcaster = true,
		shadowreceiver = false,
		layer = 0,
		shader = "Standard_VertexOutlined",
		shadersettings = {
			maxRimDist = 8.71,
			maxRimBrightness = 1,
			_Metallic = 0.1,
			_Glossiness = 0.75,
			_Outline = 0.45
		},
		shadercolors = {
			_Color = {r = 255, g = 255, b = 255},
			_RimColor = {r = 255, g = 255, b = 255},
			_EmissionColor = {255, 255, 255, 255},
			_OutColor = {40, 16, 62, 255}
		},
		texture = "White.png",
		scale = {x = 1, y = 1, z = 1}
	}
}

CreateObject{
	name = "Meteor_Tail",
	active = true,
	visible = false,
	shadowcaster = true,
	shadowreceiver = false,
	layer = 0,
	gameobject = {
		pos = {x = 0, y = 0, z = 0},
		mesh = "CornerSpheresFat.obj",
		shadowcaster = true,
		shadowreceiver = false,
		layer = 0,
		shader = "Standard_VertexOutlined",
		shadersettings = {
			maxRimDist = 8.71,
			maxRimBrightness = 1,
			_Metallic = 0.5,
			_Glossiness = 0.65,
			_Outline = 0.18
		},
		shadercolors = {
			_Color = {r = 255, g = 255, b = 255},
			_RimColor = {r = 255, g = 255, b = 255},
			_EmissionColor = {255, 255, 255, 255},
			_OutColor = {40, 16, 62, 255}
		},
		texture = "White.png",
		scale = {x = 1, y = 1, z = 1}
	}
}

SetVideoScreenTransform{
	pos = {1.5, -1.199, 3.823},
	rot = {28.65, 0, 0},
	scale = {3, 1.68888, 1}
}

SetScene{
	environment = "blank",
	heightcorrection = "lower_orbs",

	fogenabled = true,
	fogcolor = {240, 196, 214, farGreen}, -- the last number is not fog: it carries FAR_GREEN to the bundle
	fogdensity = packedKnobs, -- not a real density: linear fog ignores it, the arena shaders decode it
	fogstart = 52,
	fogend = VISIBILITY,
	ambientlight = {150, 138, 160, 255},

	glowpasses = 0,
	glowspread = 0,
	radialblur_strength = 0,
	airdebris_count = 0,
	use_intro_swoop_cam = false,
	hide_default_background_verticals = true,
	water = false,
	usedefaultrails = false,
	towropes = false,
	minimap_colormode = "greyscale"
}

--------------------------------------
--ignore EVERYTHING below this point--
--------------------------------------
SetPlayer{
	showsurfer = false,
	showboard = false,
	cameramode = "third",
	camfirst = {
		pos = {0, 1.84, -0.8},
		rot = {20, 0, 0},
		strafefactor = 0
	},
	camthird = {
		pos = {8, 2, 0},
		rot = {0, 313.92, 0},
		strafefactor = 0,
		pos2 = {12, 2, 0},
		rot2 = {0, 313.92, 0},
		strafefactorFar = 0,
		transitionspeed = 1
	},
	vehicle = {
		scale = {x = 0, y = 0, z = 0}
	}
}

SetWake{
	height = 0
}

SetTrackColors{
	{r = 26, g = 157, b = 242},
	{r = 42, g = 215, b = 214},
	{r = 125, g = 168, b = 33},
	{r = 243, g = 194, b = 53},
	{r = 166, g = 19, b = 15}
}
