// Smooth shapes with pixel-art paint: matte diffuse light, baked contact shadow in vertex colour, no shine.
Shader "Boltwatch/PixelLit"
{
    Properties
    {
        _BaseMap ("Paint", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        [HDR] _Emission ("Glow", Color) = (0,0,0,0)
        [HDR] _Flash ("Hit flash", Color) = (0,0,0,0)
        _Cutoff ("Cutout", Range(0,1)) = 0
        _Baked ("Use baked contact shadow", Range(0,1)) = 0
        _Rim ("Edge light", Color) = (0,0,0,0)
        _Solid ("Never thins out", Range(0,1)) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2
        _Mark ("Stencil mark", Float) = 0
        _Near ("Fades right at the lens", Range(0,1)) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Cull [_Cull]
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST; half4 _Color; half4 _Emission; half4 _Flash; half _Cutoff; half _Baked; half _Cull; half _Solid; half4 _Rim; half _Mark; half _Near;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        half4 _AmbSky, _AmbSide, _AmbGround; float4 _HeroAt; float4 _Under[8];
        // Anything that gets between the camera and the hero thins out into pixels
        void SeeThrough(float3 w, float4 pos)
        {
            if (_HeroAt.w < .5 || _Solid > .5) return; static const float b[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 }; uint2 q = uint2(pos.xy / 2) % 4; float grain = (b[q.y * 4 + q.x] + .5) / 16;
            float3 eye = GetCameraPositionWS(), d = _HeroAt.xyz - eye, f = w - eye;
            // In the narrow rooms below the hall, lamps, pipes and robots right at the lens dissolve. Walls stay
            if (_Near > .5 && _HeroAt.y < .9) clip(grain - 1.02 * (1 - saturate((length(f) - .5) / .6)));
            float L = length(d); d /= L; float a = dot(f, d); if (a > L - .6 || a < 0) return;
            if (w.y < _HeroAt.y - .65) return;
            // Ledges, pipes and rubble right at the lens vanish; the wall itself always stays
            if (length(f) < 1 && length(w.xz) > 10.4 && length(w.xz) < 11.8) clip(-1);
            float k = length(f - d * a) / (.75 * a / L + .06); if (k >= 1) return; clip(grain - saturate((1 - k) * 2.2) * .74);
        }
        struct A { float4 pos : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; half4 col : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        ENDHLSL

        Pass
        {
            Name "Forward"
            Tags { "LightMode"="UniversalForward" }
            Stencil { Ref [_Mark] Comp Always Pass Replace }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fog
            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 n : TEXCOORD1; float3 w : TEXCOORD2; half4 col : COLOR; half fog : TEXCOORD3; };
            V vert (A i)
            {
                V o; o.w = TransformObjectToWorld(i.pos.xyz); o.pos = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n);
                o.uv = TRANSFORM_TEX(i.uv, _BaseMap); o.col = i.col; o.fog = ComputeFogFactor(o.pos.z); return o;
            }
            half4 frag (V i, bool front : SV_IsFrontFace) : SV_Target
            {
                half4 t = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv) * _Color; clip(t.a - _Cutoff); SeeThrough(i.w, i.pos);
                float3 n = normalize(i.n) * (front ? 1 : -1);
                half ao = lerp(1, lerp(0.38, 1, i.col.r), _Baked);
                half3 amb = n.y > 0 ? lerp(_AmbSide.rgb, _AmbSky.rgb, n.y) : lerp(_AmbSide.rgb, _AmbGround.rgb, -n.y);
                half3 light = amb * ao; half shade = 1;
                // Lamps cast no shadows below the hall, so a soft dark spot on the floor holds everyone to the ground
                if (_HeroAt.y < .9 && n.y > .7) for (int s = 0; s < 8; s++) { float3 g = i.w - _Under[s].xyz; if (abs(g.y) < .3) { half k0 = 1 - saturate(length(g.xz) / max(_Under[s].w, .001)); shade *= 1 - .72 * k0 * k0 * (3 - 2 * k0); } }
                Light m = GetMainLight(TransformWorldToShadowCoord(i.w));
                light += m.color * (saturate(dot(n, m.direction)) * m.shadowAttenuation);
                #if defined(_ADDITIONAL_LIGHTS)
                uint count = GetAdditionalLightsCount();
                for (uint k = 0; k < count; k++) { Light l = GetAdditionalLight(k, i.w); light += l.color * (l.distanceAttenuation * saturate(dot(n, l.direction) * 0.85 + 0.15)) * ao; }
                #endif
                // A thin edge of daylight, so fighters stand out from the dark hall
                half rim = 1 - saturate(dot(n, normalize(GetCameraPositionWS() - i.w))); light *= shade; light += _Rim.rgb * (rim * rim * rim * saturate(n.y * .6 + .7));
                half3 c = t.rgb * light + _Emission.rgb + _Flash.rgb;
                return half4(MixFog(c, i.fog), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode"="ShadowCaster" }
            ZWrite On ColorMask 0
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;
            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert (A i)
            {
                V o; float3 w = TransformObjectToWorld(i.pos.xyz); float3 n = TransformObjectToWorldNormal(i.n);
                o.pos = TransformWorldToHClip(ApplyShadowBias(w, n, _LightDirection));
                #if UNITY_REVERSED_Z
                o.pos.z = min(o.pos.z, UNITY_NEAR_CLIP_VALUE);
                #else
                o.pos.z = max(o.pos.z, UNITY_NEAR_CLIP_VALUE);
                #endif
                o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o;
            }
            half4 frag (V i) : SV_Target { clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff); return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode"="DepthOnly" }
            ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert (A i) { V o; o.pos = TransformObjectToHClip(i.pos.xyz); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o; }
            half4 frag (V i) : SV_Target { clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff); return 0; }
            ENDHLSL
        }
    }
}
