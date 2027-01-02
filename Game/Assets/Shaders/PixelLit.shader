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
        _Sway ("Moves in the wind, metres", Range(0,.5)) = 0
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
            float4 _BaseMap_ST; half4 _Color; half4 _Emission; half4 _Flash; half _Cutoff; half _Baked; half _Cull; half _Solid; half4 _Rim; half _Mark; half _Near; half _Sway;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        float4 _Wind;      // the way it blows and how hard
        // Leaves, flags and palms hang from their upper edge and move the more the further down they reach
        float3 Blown(float3 w, float2 uv) { if (_Sway <= 0) return w; float f = 1 - saturate(uv.y); f *= f; float t = _Time.y, a = dot(w.xz, float2(.7, .45)); float s = sin(t * 1.5 + a) * .6 + sin(t * 3.7 + a * 2.3 + w.y) * .28 + .45 * (.5 + .5 * sin(t * .37 + a * .21)); w.xz += _Wind.xy * (s * f * _Sway * _Wind.z); w.y += abs(s) * f * _Sway * _Wind.z * .25; return w; }
        // Light that falls through the clouds wanders over the ground with them
        float Hash(float2 p) { float3 q = frac(p.xyx * .1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
        float Soft(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(Hash(i), Hash(i + float2(1, 0)), f.x), lerp(Hash(i + float2(0, 1)), Hash(i + 1), f.x), f.y); }
        half Break(float3 w) { float2 p = w.xz * .075 - _Wind.xy * (_Time.y * .055); return smoothstep(.36, .68, Soft(p) * .7 + Soft(p * 2.3 + 4) * .3); }
        half4 _AmbSky, _AmbSide, _AmbGround, _OutSky, _OutSide, _OutGround; float4 _HazeIn, _HazeOut; float4 _HeroAt;
        // Under the open sky or not: City Hall's front is the border. Each side keeps its own light and haze, whichever side the hero is on
        half Open(float3 w) { return max(smoothstep(33.2, 33.9, w.z), max(step(24, abs(w.x)), smoothstep(14.5, 16, w.y))); }
        float4 _Under[8];
        // Anything that gets between the camera and the hero thins out into pixels
        void SeeThrough(float3 w, float4 pos)
        {
            if (_HeroAt.w < .5) return; static const float b[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 }; uint2 q = uint2(pos.xy / 2) % 4; float grain = (b[q.y * 4 + q.x] + .5) / 16;
            float3 eye = GetCameraPositionWS(), d = _HeroAt.xyz - eye, f = w - eye;
            // With the back to a wall the camera comes up to the hero's head: then the hero thins out as a whole
            if (_Solid > .5) { clip(grain - 1.02 * (1 - saturate((length(d + float3(0, .62, 0)) - .5) / .4))); return; }
            // Everywhere but in the hall, lamps, pipes and robots right at the lens dissolve. Walls stay
            if (_Near > .5 && _HeroAt.w > 1.5) clip(grain - 1.02 * (1 - saturate((length(f) - .5) / .6)));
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
                V o; o.w = Blown(TransformObjectToWorld(i.pos.xyz), i.uv); o.pos = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n);
                o.uv = TRANSFORM_TEX(i.uv, _BaseMap); o.col = i.col; o.fog = ComputeFogFactor(o.pos.z); return o;
            }
            half4 frag (V i, bool front : SV_IsFrontFace) : SV_Target
            {
                half4 t = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv) * _Color; clip(t.a - _Cutoff); SeeThrough(i.w, i.pos);
                float3 n = normalize(i.n) * (front ? 1 : -1);
                half ao = lerp(1, lerp(0.38, 1, i.col.r), _Baked);
                half sky = Open(i.w); half3 flank = lerp(_AmbSide.rgb, _OutSide.rgb, sky);
                half3 amb = n.y > 0 ? lerp(flank, lerp(_AmbSky.rgb, _OutSky.rgb, sky), n.y) : lerp(flank, lerp(_AmbGround.rgb, _OutGround.rgb, sky), -n.y);
                half3 light = amb * ao; half shade = 1;
                // Lamps cast no shadows, so a soft dark spot on the floor holds everyone to the ground
                if (_HeroAt.w > 1.5 && n.y > .7) for (int s = 0; s < 8; s++) { float3 g = i.w - _Under[s].xyz; if (abs(g.y) < .3) { half k0 = 1 - saturate(length(g.xz) / max(_Under[s].w, .001)); shade *= 1 - .72 * k0 * k0 * (3 - 2 * k0); } }
                Light m = GetMainLight(TransformWorldToShadowCoord(i.w));
                half open = 1, air = 1; if (_Wind.w > .01) { half br = Break(i.w); open = lerp(1, .22 + 1.75 * br, _Wind.w); air = lerp(1, .84 + .30 * br, _Wind.w); } light *= air;
                light += m.color * (saturate(dot(n, m.direction)) * m.shadowAttenuation * open);
                #if defined(_ADDITIONAL_LIGHTS)
                uint count = GetAdditionalLightsCount();
                for (uint k = 0; k < count; k++) { Light l = GetAdditionalLight(k, i.w); light += l.color * (l.distanceAttenuation * saturate(dot(n, l.direction) * 0.85 + 0.15)) * ao; }
                #endif
                // A thin edge of daylight, so fighters stand out from the dark hall
                half rim = 1 - saturate(dot(n, normalize(GetCameraPositionWS() - i.w))); light *= shade; light += _Rim.rgb * (rim * rim * rim * saturate(n.y * .6 + .7));
                half3 c = t.rgb * light + _Emission.rgb + _Flash.rgb;
                float4 haze = lerp(_HazeIn, _HazeOut, sky); float f = i.fog * haze.a; return half4(lerp((half3)haze.rgb, c, (half)saturate(exp(-f * f))), 1);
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
                V o; float3 w = Blown(TransformObjectToWorld(i.pos.xyz), i.uv); float3 n = TransformObjectToWorldNormal(i.n);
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
            V vert (A i) { V o; o.pos = TransformWorldToHClip(Blown(TransformObjectToWorld(i.pos.xyz), i.uv)); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o; }
            half4 frag (V i) : SV_Target { clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff); return 0; }
            ENDHLSL
        }
    }
}
