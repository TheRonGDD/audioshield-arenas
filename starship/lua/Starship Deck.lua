-- ============================================================================
--   STARSHIP DECK : Orbital Cruiser  (version 2, one Unity bundle)
--
--   KNOBS - change a number, save, restart the song. No rebuild needed.
--   1.0 is the designed value. Range 0 to 4.95, in steps of 0.05.
-- ============================================================================
BRIGHTNESS = 1.0   -- everything (0.8 = darker, moodier. 1.3 = brighter)
MUSIC      = 1.0   -- how hard lights, engines and lightning follow the music (0 = steady)
SPEED      = 1.0   -- how fast ice and dust stream past (0 = parked, 0.5 = gentle, 2 = racing)
NEBULA     = 1.0   -- coloured clouds in space (1 = barely there, 0 = black sky with stars, 4 = colourful)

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
packedKnobs = knob(BRIGHTNESS, 4) + 100 * knob(MUSIC, 0) + 10000 * knob(SPEED, 0)
if packedKnobs < 101 then packedKnobs = packedKnobs + 100 end -- keep it recognisable to the shaders

-- crisp classic high-contrast shield and orb colours against deep space
spaceColors = { {45, 155, 255, 255}, {255, 68, 18, 255}, {150, 62, 245, 255} }
SetOrbColors(spaceColors)
SetShieldColors(spaceColors)
SetSparkColors(spaceColors)

SetSkybox{
	skysphere = "ship_sky.png",
	emissionmap = "ship_sky.png",
	color = {255, 255, 255},
	sphererot = {0, 0, 0}
}

-- light for the game's own shields and orbs (the arena lights itself in its shaders)
CreateLight{
	type = "directional",
	range = 400,
	intensity = 1.0 * BRIGHTNESS,
	shadows = {type = "none"},
	transform = {position = {0, 0, 0}, rotation = {27, 242, 0}},
	color = {255, 244, 226}
}
CreateLight{
	type = "directional",
	range = 400,
	intensity = 0.55 * BRIGHTNESS,
	shadows = {type = "none"},
	transform = {position = {0, 0, 0}, rotation = {20, 25, 0}},
	color = {190, 214, 255}
}

-----------------------------------------
--  the whole arena: one Unity bundle  --
-----------------------------------------
CreateObject{
	name = "starship_arena",
	active = true,
	visible = true,
	gameobject = {
		assetBundle = "starship.unity3d",
		prefabKeepExistingMaterial = true,
		layer = 13,
		transform = {pos = {x = 0, y = 0, z = 0}, rot = {x = 0, y = 0, z = 0}, scale = {x = 1, y = 1, z = 1}}
	}
}

-----------------------------------------
--                                     --
--            create orbs              --
--                                     --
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
			_Metallic = 0.15,
			_Glossiness = 0.35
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
			_Metallic = 0.9,
			_Glossiness = 0.2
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

	fogenabled = true, -- starts beyond everything, so nothing is fogged. These numbers only carry the knobs to the shaders
	fogcolor = {8, 9, 14, 255},
	fogdensity = packedKnobs,
	fogstart = 1990,
	fogend = 2000 + 1000 * NEBULA,
	ambientlight = {92, 96, 116, 255},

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
