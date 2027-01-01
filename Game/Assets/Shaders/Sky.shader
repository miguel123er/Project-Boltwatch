// An overcast sky over the ocean: a dull band of light at the horizon, heavy pixel clouds that drift.
Shader "Boltwatch/Sky"
{
    Properties { _Top ("Top", Color) = (.12,.155,.175,1) _Low ("Horizon", Color) = (.33,.375,.355,1) }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            half4 _Top, _Low;
            struct V { float4 pos : SV_POSITION; float3 d : TEXCOORD0; };
            V vert (float4 p : POSITION) { V o; o.pos = TransformObjectToHClip(p.xyz); o.d = p.xyz; return o; }
            float h (float2 p) { return frac(sin(dot(p, float2(41.3, 289.1))) * 43758.5); }
            float n (float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1,0)), f.x), lerp(h(i + float2(0,1)), h(i + 1), f.x), f.y); }
            half4 frag (V i) : SV_Target
            {
                float3 d = normalize(i.d); half4 c = lerp(_Low, _Top, saturate(d.y * 1.3));
                if (d.y > .05) { float2 p = floor(d.xz / (d.y + .15) * 40) / 40 + _Time.y * .004; float v = n(p * 2) * .6 + n(p * 5) * .3 + n(p * 11) * .1; c.rgb = lerp(c.rgb, half3(.40, .43, .42), floor(smoothstep(.34, .74, v) * 5) / 5 * .62); }
                return c;
            }
            ENDHLSL
        }
    }
}
