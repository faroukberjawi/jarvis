// The Jarvis sphere: thousands of glowing dots on a ball whose surface waves like liquid.
// Moods: "idle" and "thinking" (still), "talking" (moves, only while his voice plays).
// While Jarvis speaks, his voice loudness (setVoiceLevel) adds wave height on top.
import * as THREE from "three";

const canvas = document.getElementById("sphere");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setClearColor(0x000000, 1);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
camera.position.set(0, 0, 3.7);

// --- Dots placed evenly on a ball (Fibonacci sphere) ---
const COUNT = 6000;
const positions = new Float32Array(COUNT * 3);
const seeds = new Float32Array(COUNT);
const golden = Math.PI * (3 - Math.sqrt(5));
for (let i = 0; i < COUNT; i++) {
  const y = 1 - (i / (COUNT - 1)) * 2;
  const r = Math.sqrt(1 - y * y);
  const t = golden * i;
  positions.set([Math.cos(t) * r, y, Math.sin(t) * r], i * 3);
  seeds[i] = Math.random();
}
const geometry = new THREE.BufferGeometry();
geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
geometry.setAttribute("seed", new THREE.BufferAttribute(seeds, 1));

// --- The shader: moves each dot in and out with smooth 3D noise, colors blue -> purple -> pink ---
const uniforms = {
  uTime: { value: 0 },
  uAmp: { value: 0.08 },       // how tall the waves are
  uSpeed: { value: 0.25 },     // how fast the waves move
  uSize: { value: 3.4 },
  uPixelRatio: { value: renderer.getPixelRatio() },
};

const material = new THREE.ShaderMaterial({
  uniforms,
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  vertexShader: /* glsl */ `
    uniform float uTime, uAmp, uSpeed, uSize, uPixelRatio;
    attribute float seed;
    varying float vMix;
    varying float vGlow;
    varying float vDepth;

    // Simplex noise (Ashima Arts / Stefan Gustavson, MIT license)
    vec3 mod289(vec3 x){return x-floor(x*(1.0/289.0))*289.0;}
    vec4 mod289(vec4 x){return x-floor(x*(1.0/289.0))*289.0;}
    vec4 permute(vec4 x){return mod289(((x*34.0)+1.0)*x);}
    vec4 taylorInvSqrt(vec4 r){return 1.79284291400159-0.85373472095314*r;}
    float snoise(vec3 v){
      const vec2 C=vec2(1.0/6.0,1.0/3.0); const vec4 D=vec4(0.0,0.5,1.0,2.0);
      vec3 i=floor(v+dot(v,C.yyy)); vec3 x0=v-i+dot(i,C.xxx);
      vec3 g=step(x0.yzx,x0.xyz); vec3 l=1.0-g; vec3 i1=min(g.xyz,l.zxy); vec3 i2=max(g.xyz,l.zxy);
      vec3 x1=x0-i1+C.xxx; vec3 x2=x0-i2+C.yyy; vec3 x3=x0-D.yyy;
      i=mod289(i);
      vec4 p=permute(permute(permute(i.z+vec4(0.0,i1.z,i2.z,1.0))+i.y+vec4(0.0,i1.y,i2.y,1.0))+i.x+vec4(0.0,i1.x,i2.x,1.0));
      float n_=0.142857142857; vec3 ns=n_*D.wyz-D.xzx;
      vec4 j=p-49.0*floor(p*ns.z*ns.z); vec4 x_=floor(j*ns.z); vec4 y_=floor(j-7.0*x_);
      vec4 x=x_*ns.x+ns.yyyy; vec4 y=y_*ns.x+ns.yyyy; vec4 h=1.0-abs(x)-abs(y);
      vec4 b0=vec4(x.xy,y.xy); vec4 b1=vec4(x.zw,y.zw);
      vec4 s0=floor(b0)*2.0+1.0; vec4 s1=floor(b1)*2.0+1.0; vec4 sh=-step(h,vec4(0.0));
      vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy; vec4 a1=b1.xzyw+s1.xzyw*sh.zzww;
      vec3 p0=vec3(a0.xy,h.x); vec3 p1=vec3(a0.zw,h.y); vec3 p2=vec3(a1.xy,h.z); vec3 p3=vec3(a1.zw,h.w);
      vec4 norm=taylorInvSqrt(vec4(dot(p0,p0),dot(p1,p1),dot(p2,p2),dot(p3,p3)));
      p0*=norm.x; p1*=norm.y; p2*=norm.z; p3*=norm.w;
      vec4 m=max(0.6-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.0); m=m*m;
      return 42.0*dot(m*m,vec4(dot(p0,x0),dot(p1,x1),dot(p2,x2),dot(p3,x3)));
    }

    void main() {
      vec3 p = position;
      float t = uTime;   // already includes the speed (see frame())
      float n = snoise(p * 1.6 + vec3(0.0, t, t * 0.7)) * 0.7
              + snoise(p * 3.2 - vec3(t * 1.3, 0.0, t)) * 0.3;
      vec3 moved = p * (1.0 + n * uAmp);

      vMix = clamp(p.x * 0.5 + p.y * 0.3 + 0.5, 0.0, 1.0);  // where along blue->pink this dot sits
      vGlow = 0.55 + 0.45 * smoothstep(-0.5, 0.8, n);       // wave tops glow brighter

      vec4 mv = modelViewMatrix * vec4(moved, 1.0);
      vDepth = smoothstep(-5.0, -2.6, mv.z);                 // dots at the back fade out
      gl_Position = projectionMatrix * mv;
      gl_PointSize = uSize * uPixelRatio * (0.7 + seed * 0.6) * (3.4 / -mv.z);
    }
  `,
  fragmentShader: /* glsl */ `
    varying float vMix;
    varying float vGlow;
    varying float vDepth;
    void main() {
      float d = length(gl_PointCoord - 0.5);
      if (d > 0.5) discard;
      float soft = smoothstep(0.5, 0.0, d);
      vec3 blue = vec3(0.25, 0.45, 1.0);
      vec3 purple = vec3(0.62, 0.32, 1.0);
      vec3 pink = vec3(1.0, 0.33, 0.62);
      vec3 col = vMix < 0.5 ? mix(blue, purple, vMix * 2.0) : mix(purple, pink, (vMix - 0.5) * 2.0);
      gl_FragColor = vec4(col * vGlow * 1.25, soft * (0.3 + 0.7 * vDepth));
    }
  `,
});

const dots = new THREE.Points(geometry, material);
scene.add(dots);

// --- Moods ---
const MOODS = {
  // fruk: the sphere stays still until Jarvis actually speaks.
  idle:     { amp: 0.06, speed: 0.0,  spin: 0.0 },
  thinking: { amp: 0.06, speed: 0.0,  spin: 0.0 },
  talking:  { amp: 0.09, speed: 0.3,  spin: 0.05 },   // only while his voice plays; loudness adds waves on top
};
let mood = MOODS.idle;
let kick = 0;   // extra wave height from incoming text, fades out quickly
let voice = 0;  // how loud Jarvis is speaking right now (0..1), smoothed

export function setMood(name) { mood = MOODS[name] ?? MOODS.idle; }
export function pulse(strength = 1) { kick = Math.min(kick + 0.02 + strength * 0.003, 0.12); }
// Called by voice.js every frame: louder voice = taller waves, so the sphere moves as he talks.
export function setVoiceLevel(level) { voice += (level - voice) * 0.35; }

// --- Resize with the window ---
function resize() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(canvas);
resize();

// --- Animation loop: ease toward the current mood every frame ---
const clock = new THREE.Clock();
let baseAmp = uniforms.uAmp.value;
let spinClock = 0;   // seconds since start, for the gentle tilt
function frame() {
  const dt = Math.min(clock.getDelta(), 0.1);
  const ease = 1 - Math.exp(-dt * 3);
  kick *= Math.exp(-dt * 4);
  baseAmp += (mood.amp + kick - baseAmp) * ease;
  uniforms.uAmp.value = baseAmp + voice * 0.16;   // the voice adds on top right away, no lag
  uniforms.uSpeed.value += (mood.speed - uniforms.uSpeed.value) * ease;
  // The wave clock moves at the current speed. (Before, time x speed jumped ahead whenever
  // the speed changed, which made the sphere race for a moment: that was the "fast" glitch.)
  uniforms.uTime.value += dt * uniforms.uSpeed.value;
  if (mood.spin) spinClock += dt;
  dots.rotation.y += dt * mood.spin;
  if (mood.spin) dots.rotation.x = Math.sin(spinClock * 0.1) * 0.15;
  renderer.render(scene, camera);
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
