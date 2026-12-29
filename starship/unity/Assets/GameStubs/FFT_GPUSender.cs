using UnityEngine;
// Stand-in for the class of the same name inside the game's Assembly-CSharp. Only the serialized fields matter:
// when the bundle loads in Audioshield, the real component runs and feeds the live spectrum to the material.
public class FFT_GPUSender : MonoBehaviour { public MeshRenderer targetRenderer; public string shaderTexName = "_SpectrumTex"; public float smoothedRateUp = 1f; public float smoothedRateDown = 1f; public Texture2D fftTex; }
