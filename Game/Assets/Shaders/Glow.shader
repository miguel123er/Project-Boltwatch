// Unlit vertex-coloured effects: dust, sparks, steam, swing trails and the daylight shaft.
Shader "Boltwatch/Glow"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        [Enum(UnityEngine.Rendering.BlendMode)] _Dst ("Blend", Float) = 10
        _Shaft ("Light shaft", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha [_Dst] ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _MainTex_ST; half4 _Color; float _Dst; float _Shaft;
            CBUFFER_END
            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            struct A { float4 pos : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; half4 col : COLOR; };
            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : COLOR; float3 n : TEXCOORD1; float3 w : TEXCOORD2; };
            V vert (A i) { V o; o.w = TransformObjectToWorld(i.pos.xyz); o.pos = TransformWorldToHClip(o.w); o.uv = TRANSFORM_TEX(i.uv, _MainTex); o.col = i.col; o.n = TransformObjectToWorldNormal(i.n); return o; }
            half4 frag (V i) : SV_Target
            {
                half4 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv) * _Color;
                if (_Shaft > 0.5) { float3 v = normalize(GetCameraPositionWS() - i.w); half f = abs(dot(normalize(i.n), v)); f *= f; c.a *= 1.15 * f * f * smoothstep(0, .25, i.uv.y) * smoothstep(1, .6, i.uv.y) * saturate((distance(GetCameraPositionWS(), i.w) - 1) / 4); return c; }
                return c * i.col;
            }
            ENDHLSL
        }
    }
}
