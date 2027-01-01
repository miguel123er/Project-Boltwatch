// A storm that never quite arrives: two layers of pixel clouds on the move, a dull break of light behind the cathedral, curtains of rain over the sea and now and then a flash inside the clouds.
Shader "Boltwatch/Sky"
{
    Properties { _Break ("Light in the break", Range(0,2)) = 1 }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float _Break; float4 _Bolt;      // where the last flash is (turn, in radians) and how bright it still is
            struct V { float4 pos : SV_POSITION; float3 d : TEXCOORD0; };
            V vert (float4 p : POSITION) { V o; o.pos = TransformObjectToHClip(p.xyz); o.d = p.xyz; return o; }
            float h (float2 p) { float3 q = frac(p.xyx * .1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
            float n (float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1,0)), f.x), lerp(h(i + float2(0,1)), h(i + 1), f.x), f.y); }
            float fbm (float2 p) { return n(p) * .5 + n(p * 2.03 + float2(7.1, 3.7)) * .27 + n(p * 4.1 + float2(1.3, 9.2)) * .15 + n(p * 8.3 + float2(4.4, 2.9)) * .08; }
            half4 frag (V i) : SV_Target
            {
                float3 d = normalize(i.d); float y = d.y, up = saturate(y), t = _Time.y; float3 c = lerp(float3(.110, .132, .122), float3(.030, .041, .048), pow(saturate(up * 1.3), .55));
                float g = saturate(dot(d, normalize(float3(-.34, .38, 1)))), glow = (pow(g, 7) * .75 + pow(g, 40) * .55) * _Break; c += float3(.30, .235, .135) * glow;
                // High and thin, almost still
                float2 q1 = floor(d.xz / (up + .16) * 64); float2 p1 = q1 / 64; float v = fbm(p1 * 1.5 + t * float2(.006, .002)), k = floor(smoothstep(.36, .70, v) * 5 + h(q1) * .8) / 5; c = lerp(c, float3(.074, .088, .088), saturate(k) * .72 * smoothstep(0, .14, y));
                // Low and heavy, lit from the break, folding as it drifts
                float2 q = floor(d.xz / (up + .10) * 60), p = q / 60; float w = fbm(float2(p.x * .9 + 5, p.y * .9 + t * .004)); float2 a = p * .95 + w * float2(1.1, .7) + t * float2(.020, .007); float v2 = fbm(a), to = fbm(a + float2(-.09, .30));
                float m = smoothstep(.40, .60, v2) * smoothstep(.02, .13, y), side = saturate((v2 - to) * 3.2 + .30), deep = smoothstep(.48, .80, v2);
                float3 body = float3(.014, .018, .021) + float3(.072, .086, .090) * (side * (1 - .55 * deep)) + float3(.44, .32, .17) * (glow * side * (1 - deep)); c = lerp(c, body, m * .95);
                float rim = (smoothstep(.38, .44, v2) - smoothstep(.44, .54, v2)) * smoothstep(.03, .15, y); c += float3(.10, .090, .062) * (rim * (.10 + glow * 1.5));
                float turn = atan2(d.x, d.z), slant = turn + y * .35; float rain = smoothstep(.50, .76, n(float2(turn * 3.1 + t * .012, 2.5))) * smoothstep(.40, .06, y) * (.5 + .5 * n(float2(floor(slant * 130), floor(y * 26) + floor(t * 2)))); c = lerp(c, float3(.026, .034, .036), rain * .45);
                c += float3(.42, .50, .56) * (_Bolt.y * pow(saturate(cos(turn - _Bolt.x)), 9) * smoothstep(.85, .10, y) * (.2 + v2 * 1.4));
                // Painted in a limited number of tones, like everything else
                static const float b[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 }; uint2 e = uint2(int2(floor(d.xz / (up + .10) * 170)) + 65536) % 4; float tone = sqrt(max(c.r, max(c.g, c.b))), step_ = floor(tone * 32 + (b[e.y * 4 + e.x] + .5) / 16) / 32; tone = max(tone, .0001); float s = step_ / tone; c *= lerp(1, s * s, smoothstep(.05, .22, y));
                return half4(c * 1.15, 1);
            }
            ENDHLSL
        }
    }
}
