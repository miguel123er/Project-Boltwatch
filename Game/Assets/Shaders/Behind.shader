// The hero where something stands in front: a dim shape with a brighter edge, never over the parts you can already see.
Shader "Boltwatch/Behind"
{
    Properties { _Tint ("Tint", Color) = (.30,.50,.50,1) }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="AlphaTest+30" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            ZTest Greater ZWrite Off Cull Back Blend SrcAlpha OneMinusSrcAlpha
            Stencil { Ref 7 Comp NotEqual Pass Replace }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Tint;
            CBUFFER_END
            struct A { float4 pos : POSITION; float3 n : NORMAL; };
            struct V { float4 pos : SV_POSITION; float3 n : TEXCOORD0; float3 w : TEXCOORD1; };
            V vert (A i) { V o; o.w = TransformObjectToWorld(i.pos.xyz); o.pos = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); return o; }
            float4 _HeroAt;
            half4 frag (V i) : SV_Target { clip(i.w.y - _HeroAt.y + .87); half rim = 1 - saturate(dot(normalize(i.n), normalize(GetCameraPositionWS() - i.w))); return half4(_Tint.rgb * (.35 + 1.1 * rim * rim), (.42 + .45 * rim) * saturate((length(_HeroAt.xyz + float3(0, .62, 0) - GetCameraPositionWS()) - .6) / .5)); }
            ENDHLSL
        }
    }
}
