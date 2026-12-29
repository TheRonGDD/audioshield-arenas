-- ============================================================================
--   ABYSS : Twenty Thousand Leagues
--
--   LIGHTING KNOBS - change a number, save, restart the song. No rebuild needed.
--   1.0 is the designed value. Range 0 to 4.95, in steps of 0.05.
-- ============================================================================
LAMP_BRIGHTNESS  = 1.0   -- the Nautilus searchlight and its visible beam (0 = off)
LAMP_SPREAD      = 1.0   -- width of the pool of light around the player
WATER_BRIGHTNESS = 1.0   -- dim blue glow of the open water (higher = clearer silhouettes)
VISIBILITY       = 130   -- metres before the water swallows everything (60 murky .. 220 clear)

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
packedKnobs = knob(LAMP_BRIGHTNESS, 0) + 100 * knob(LAMP_SPREAD, 4) + 10000 * knob(WATER_BRIGHTNESS, 1)

-- same curve the shaders use, so far-away orbs fade into exactly the same water colour
function water(c)
	c = c * WATER_BRIGHTNESS
	return math.floor(255 * math.pow(c * (1 + c * 0.16) / (1 + c), 0.4545) + 0.5)
end
waterFog = {water(0.0038), water(0.0245), water(0.0420), 255}

-- bright, clean orb colours against the dark water
abyssColors = { {30, 165, 255, 255}, {255, 74, 22, 255}, {178, 70, 255, 255} }
SetOrbColors(abyssColors)
SetShieldColors(abyssColors)
SetSparkColors(abyssColors)

SetSkybox{
	skysphere = "abyss_sky.png",
	emissionmap = "abyss_sky.png",
	color = {255, 255, 255},
	sphererot = {0, 0, 0}
}

-- lamplight for the game's own shields and orbs (the arena lights itself in its shaders)
CreateLight{
	type = "point",
	range = 10,
	intensity = 0.9 * LAMP_BRIGHTNESS,
	shadows = {type = "none"},
	transform = {position = {0.3, 4.0, -3.2}, rotation = {0, 0, 0}},
	color = {255, 232, 196}
}

-----------------------------------------
--  the whole arena: one Unity bundle  --
-----------------------------------------
CreateObject{
	name = "abyss_arena",
	active = true,
	visible = true,
	gameobject = {
		assetBundle = "abyss.unity3d",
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
		shader = "Standard",
		shadersettings = {
			maxRimDist = 8.71,
			maxRimBrightness = 1,
			_Metallic = 0.1,
			_Glossiness = 0.75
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
		shader = "Standard",
		shadersettings = {
			maxRimDist = 8.71,
			maxRimBrightness = 1,
			_Metallic = 0.5,
			_Glossiness = 0.65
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

SetVideoScreenTransform{
	pos = {1.5, -1.199, 3.823},
	rot = {28.65, 0, 0},
	scale = {3, 1.68888, 1}
}

SetScene{
	environment = "blank",
	heightcorrection = "lower_orbs",

	fogenabled = true,
	fogcolor = waterFog,
	fogdensity = packedKnobs, -- not a real density: linear fog ignores it, the arena shaders decode it
	fogstart = 18,
	fogend = VISIBILITY,
	ambientlight = {34, 52, 62, 255},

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
