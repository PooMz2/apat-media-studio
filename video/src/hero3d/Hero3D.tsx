import React, {useEffect} from 'react';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {AccentCtx} from './parts';
import {FALLBACK_MODEL, MODELS} from './models';

export const HERO3D_MODELS: string[] = Object.keys(MODELS);

export type Hero3DProps = {
  /** One of HERO3D_MODELS; anything else renders the fallback star. */
  model: string;
  /** Seconds since the card started. All motion is a pure function of this. */
  t: number;
  /** Entrance progress 0..1 (a spring may overshoot slightly). */
  appear: number;
  /** Canvas edge in px (square). At 1080 the framing matches the Card3D sample. */
  size: number;
  /** CSS colour for secondary parts. */
  accent?: string;
  /** Orbit rings and sparkles. Default true. */
  decor?: boolean;
};

const Env: React.FC = () => {
  const {gl, scene} = useThree();
  useEffect(() => {
    const pmrem = new THREE.PMREMGenerator(gl);
    const tex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = tex;
    return () => {
      tex.dispose();
      pmrem.dispose();
    };
  }, [gl, scene]);
  return null;
};

const Ring: React.FC<{r: number; tilt: [number, number, number]; t: number; speed: number; dots: number}> = ({r, tilt, t, speed, dots}) => (
  <group rotation={tilt}>
    <mesh>
      <torusGeometry args={[r, 0.008, 8, 160]} />
      <meshBasicMaterial color="#F2D2A6" transparent opacity={0.5} />
    </mesh>
    {Array.from({length: dots}, (_, i) => {
      const a = t * speed + (i / dots) * Math.PI * 2;
      return (
        <mesh key={i} position={[Math.cos(a) * r, Math.sin(a) * r, 0]}>
          <sphereGeometry args={[0.035, 12, 12]} />
          <meshBasicMaterial color="#FFE9B0" />
        </mesh>
      );
    })}
  </group>
);

const Sparks: React.FC<{t: number}> = ({t}) => (
  <>
    {Array.from({length: 34}, (_, i) => {
      const a = i * 2.399963;
      const rad = 1.3 + ((i * 37) % 17) / 10;
      const y = (((((i * 53) % 29) / 29) * 5 - 2.5 + t * (0.1 + (i % 5) * 0.03) + 2.5) % 5) - 2.5;
      const tw = 0.5 + 0.5 * Math.sin(t * 2.2 + i);
      return (
        <mesh key={i} position={[Math.cos(a) * rad, y, Math.sin(a) * rad * 0.6]} scale={0.5 + tw}>
          <sphereGeometry args={[0.016, 8, 8]} />
          <meshBasicMaterial color="#FFE3A8" transparent opacity={0.35 + 0.6 * tw} />
        </mesh>
      );
    })}
  </>
);

export const Hero3D: React.FC<Hero3DProps> = ({model, t, appear, size, accent = '#6FE3B4', decor = true}) => {
  const def = MODELS[model] ?? MODELS[FALLBACK_MODEL];
  const Model = def.C;
  const rest = 1 - appear;
  const spin = -1.9 * rest + Math.sin(t * 0.9) * 0.55;
  return (
    <ThreeCanvas width={size} height={size} camera={{fov: 30, position: [0, 0.2, 9.2]}} gl={{antialias: true, alpha: true}}>
      <AccentCtx.Provider value={accent}>
        <Env />
        <ambientLight intensity={0.35} />
        <directionalLight position={[4, 5, 6]} intensity={2.4} color="#FFF1D0" />
        <directionalLight position={[-5, -1, 3]} intensity={1.1} color="#9C8CFF" />
        <pointLight position={[2.5, -2, 3]} intensity={14} color="#FF9A4A" />
        <group position={[0, -0.25 - 1.1 * rest + Math.sin(t * 1.4) * 0.06, 0]} scale={0.35 + 0.65 * appear} rotation={[0.1, spin, -0.05]}>
          <group rotation={[def.tilt ?? 0, 0, 0]}>
            <Model t={t} />
          </group>
        </group>
        {decor && (
          <>
            <group scale={0.4 + 0.6 * appear}>
              <Ring r={2.35} tilt={[1.25, 0.18, 0.2]} t={t} speed={0.5} dots={3} />
              <Ring r={2.75} tilt={[1.38, -0.25, -0.15]} t={t} speed={-0.32} dots={2} />
            </group>
            <Sparks t={t} />
          </>
        )}
      </AccentCtx.Provider>
    </ThreeCanvas>
  );
};
