// Still dark water with slow pixel ripples and a pale edge of sky. West of the quays it is the open harbor: nearly black, short crests running before the wind in gusts.
Shader "Boltwatch/Water"
{
    Properties { _Deep ("Deep", Color) = (.05,.13,.13,.88) _Light ("Ripple", Color) = (.30,.46,.45,.9) _Sky ("Sky", Color) = (.50,.66,.68,1) }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent-10" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Deep, _Light, _Sky;
            CBUFFER_END
            struct V { float4 pos : SV_POSITION; float3 w : TEXCOORD0; half fog : TEXCOORD1; };
            V vert (float4 p : POSITION) { V o; o.w = TransformObjectToWorld(p.xyz); o.pos = TransformWorldToHClip(o.w); o.fog = ComputeFogFactor(o.pos.z); return o; }
            float hash (float2 p) { p = frac(p * float2(.1031, .1030) + .17); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x * 7.13); }
            float noise (float2 p) { float2 i = floor(p), f = p - i; f = f * f * (3 - 2 * f); return lerp(lerp(hash(i), hash(i + float2(1, 0)), f.x), lerp(hash(i + float2(0, 1)), hash(i + 1), f.x), f.y); }
            half3 sea (float3 w, half f, float d)
            {
                float2 q = floor(w.xz * 12) / 12; float t = _Time.y; q = float2(q.x * .94 + q.y * .34, q.y * .94 - q.x * .34);
                float n = noise(q * float2(.55, 2.1) + float2(t * .10, t * .55)) * .6 + noise(q * float2(1.3, 4.6) + float2(-t * .16, t * .9)) * .4;
                half gust = smoothstep(.35, .75, noise(q * .07 + t * .03)), far = 1 - smoothstep(18, 70, d);
                half c = (step(.62, n) * .45 + step(.72, n) * .55) * (.25 + .75 * gust) * far + .16 * (1 - far) * gust;
                return lerp(half3(.010, .021, .026), half3(.075, .105, .108), c) + half3(.055, .068, .074) * f;
            }
            half4 frag (V i) : SV_Target
            {
                float2 q = floor(i.w.xz * 24) / 24; float t = _Time.y * .55;
                float v = sin(q.x * 3.1 + t) + sin(q.y * 2.7 - t * 1.2) + sin((q.x + q.y) * 4.3 + t * .7) + sin((q.x - q.y * 1.3) * 7.1 - t * 1.6) * .6;
                half band = smoothstep(2.0, 2.1, v) * .7 + smoothstep(1.3, 1.4, v) * .2;
                float3 e = normalize(GetCameraPositionWS() - i.w); half f = pow(1 - saturate(e.y), 4);
                half4 c = lerp(_Deep, _Light, band); c.rgb = lerp(c.rgb, _Sky.rgb, f * .35); c.a = saturate(c.a + f * .2);
                if (i.w.x < -58) c = half4(sea(i.w, f, distance(GetCameraPositionWS(), i.w)), 1);
                c.rgb = MixFog(c.rgb, i.fog); return c;
            }
            ENDHLSL
        }
    }
}
