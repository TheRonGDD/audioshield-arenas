using UnityEngine;
// Stand-in for the game's SetMaterialColor (see FFT_GPUSender.cs). Used to push smoothed song intensity into _Intensity.
public class SetMaterialColor : MonoBehaviour {
    public enum ColorMode { trackColor, inverseTrackColor, futureTrackColor, smoothTrackColor, blockColor, baseColor, lerpColors }
    public ColorMode colorMode; public string colorName = "_Color"; public Material materialTarget; public float colorScaler = 1f; public int futureOffset = 10; public bool scaleWithImpacts; public bool scaleWithMatchSize;
    public bool rangeColorScalerByIntensity; public float colorScalerFrom; public float colorScalerTo; public bool setFloatProperty; public string floatProperty = ""; public float floatPropertyFrom; public float floatPropertyTo; public int blockType; public GameObject targetGo; public Color baseColor; public Color baseColor2; }
