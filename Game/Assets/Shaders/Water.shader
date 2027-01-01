// Still dark water with slow pixel ripples and a pale edge of sky.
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
            half4 frag (V i) : SV_Target
            {
                float2 q = floor(i.w.xz * 24) / 24; float t = _Time.y * .55;
                float v = sin(q.x * 3.1 + t) + sin(q.y * 2.7 - t * 1.2) + sin((q.x + q.y) * 4.3 + t * .7) + sin((q.x - q.y * 1.3) * 7.1 - t * 1.6) * .6;
                half band = smoothstep(2.0, 2.1, v) * .7 + smoothstep(1.3, 1.4, v) * .2;
                float3 e = normalize(GetCameraPositionWS() - i.w); half f = pow(1 - saturate(e.y), 4);
                half4 c = lerp(_Deep, _Light, band); c.rgb = lerp(c.rgb, _Sky.rgb, f * .35); c.a = saturate(c.a + f * .2);
                c.rgb = MixFog(c.rgb, i.fog); return c;
            }
            ENDHLSL
        }
    }
}
