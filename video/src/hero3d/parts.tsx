import React, {createContext, useContext, useMemo} from 'react';
import * as THREE from 'three';

export type P = [number, number];
export type V3 = [number, number, number];

export const GOLD = '#F4B32A';
export const NAVY = '#232A63';
export const WHITE = '#F6F3FA';
export const GREEN = '#43C26A';
export const CORAL = '#FF5C6E';

export const AccentCtx = createContext('#6FE3B4');

/* ---------- materials ---------- */

type Side = {side?: THREE.Side};

export const Gold: React.FC<{glow?: number} & Side> = ({glow = 0.3, side}) => (
  <meshStandardMaterial color={GOLD} metalness={0.92} roughness={0.2} envMapIntensity={1.5} emissive="#6a3a00" emissiveIntensity={glow} side={side} />
);

/** Diffuse albedo is scaled down: the warm key + orange point light would otherwise blow plastic out to pastel under ACES. */
export const PLASTIC_ALBEDO = 0.42;
export const Plastic: React.FC<{c: string; glow?: number; rough?: number} & Side> = ({c, glow = 0, rough = 0.34, side}) => (
  <meshPhysicalMaterial color={useMemo(() => new THREE.Color(c).multiplyScalar(PLASTIC_ALBEDO), [c])} roughness={rough} metalness={0} clearcoat={0.8} clearcoatRoughness={0.12} envMapIntensity={0.45} emissive={c} emissiveIntensity={glow} side={side} />
);

export const useAccent = () => useContext(AccentCtx);
export const Accent: React.FC<{glow?: number} & Side> = ({glow = 0, side}) => <Plastic c={useAccent()} glow={glow} side={side} />;
export const Navy: React.FC = () => <Plastic c={NAVY} rough={0.3} />;
export const White: React.FC = () => <Plastic c={WHITE} rough={0.35} glow={0.05} />;
export const Silver: React.FC = () => <meshStandardMaterial color="#DDE3EF" metalness={0.9} roughness={0.22} envMapIntensity={1.4} />;
export const Glass: React.FC<{c?: string; opacity?: number}> = ({c = '#DDF1FF', opacity = 0.3}) => (
  <meshPhysicalMaterial color={c} roughness={0.05} metalness={0} clearcoat={1} clearcoatRoughness={0.05} envMapIntensity={2} transparent opacity={opacity} depthWrite={false} side={THREE.DoubleSide} />
);
/** Unlit, for flames and glowing bits. */
export const Glow: React.FC<{c: string; opacity?: number}> = ({c, opacity = 1}) => <meshBasicMaterial color={c} transparent={opacity < 1} opacity={opacity} toneMapped={false} />;

/* ---------- shapes (2D, authored centred) ---------- */

export const poly = (pts: P[], holes: P[][] = []) => {
  const s = new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
  holes.forEach((h) => s.holes.push(new THREE.Path(h.map(([x, y]) => new THREE.Vector2(x, y)))));
  return s;
};

export const roundRect = (w: number, h: number, r: number, cx = 0, cy = 0) => {
  const s = new THREE.Shape();
  const x = cx - w / 2;
  const y = cy - h / 2;
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h);
  s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r);
  s.quadraticCurveTo(x, y, x + r, y);
  return s;
};

export const starPts = (ro: number, ri: number, n = 5): P[] =>
  Array.from({length: n * 2}, (_, i) => {
    const a = Math.PI / 2 + (i * Math.PI) / n;
    const r = i % 2 ? ri : ro;
    return [Math.cos(a) * r, Math.sin(a) * r];
  });

export const boltShape = () =>
  poly([
    [0.42, 1.6],
    [-0.78, -0.12],
    [-0.08, -0.12],
    [-0.46, -1.6],
    [0.8, 0.26],
    [0.1, 0.26],
  ]);

/* ---------- geometry ---------- */

export const useGeo = <T,>(fn: () => T): T => useMemo(fn, []); // eslint-disable-line react-hooks/exhaustive-deps

/** Extrude centred on z (front face at z = depth/2 + bevel). x/y keep the shape's own coordinates. */
export const extrude = (shape: THREE.Shape | THREE.Shape[], depth: number, bevel = 0.06, segs = 4) => {
  const g = new THREE.ExtrudeGeometry(shape, {depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel * 0.9, bevelSegments: segs, curveSegments: 18});
  g.translate(0, 0, -depth / 2);
  return g;
};

export const lathe = (pts: P[], segs = 56) => new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), segs);

/** Cylinder with rounded edges, axis along y, centred. */
export const puck = (r: number, h: number, b = Math.min(0.06, h / 3), segs = 56) => {
  const pts: P[] = [[0, -h / 2]];
  const q = 5;
  for (let i = 0; i <= q; i++) {
    const a = -Math.PI / 2 + (i / q) * (Math.PI / 2);
    pts.push([r - b + Math.cos(a) * b, -h / 2 + b + Math.sin(a) * b]);
  }
  for (let i = 0; i <= q; i++) {
    const a = (i / q) * (Math.PI / 2);
    pts.push([r - b + Math.cos(a) * b, h / 2 - b + Math.sin(a) * b]);
  }
  pts.push([0, h / 2]);
  return lathe(pts, segs);
};

const UP = new THREE.Vector3(0, 1, 0);
const quatTo = (d: THREE.Vector3) => new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize());

/** Polyline of capsules: cylinders with a sphere at every joint, so corners stay round. */
export const Rod: React.FC<{pts: V3[]; r: number; children: React.ReactNode}> = ({pts, r, children}) => (
  <>
    {pts.slice(1).map((b, i) => {
      const A = new THREE.Vector3(...pts[i]);
      const B = new THREE.Vector3(...b);
      const d = B.clone().sub(A);
      return (
        <mesh key={`s${i}`} position={A.clone().add(B).multiplyScalar(0.5)} quaternion={quatTo(d)}>
          <cylinderGeometry args={[r, r, d.length(), 18, 1, true]} />
          {children}
        </mesh>
      );
    })}
    {pts.map((p, i) => (
      <mesh key={`j${i}`} position={p}>
        <sphereGeometry args={[r, 18, 12]} />
        {children}
      </mesh>
    ))}
  </>
);

/** Smooth tube through points with round caps. */
export const Tube: React.FC<{pts: V3[]; r: number; children: React.ReactNode; seg?: number}> = ({pts, r, children, seg = 64}) => {
  const key = JSON.stringify(pts);
  const g = useMemo(() => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))), seg, r, 14, false), [key, r, seg]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <>
      <mesh geometry={g}>{children}</mesh>
      {[pts[0], pts[pts.length - 1]].map((p, i) => (
        <mesh key={i} position={p}>
          <sphereGeometry args={[r, 16, 12]} />
          {children}
        </mesh>
      ))}
    </>
  );
};

/** Group at `at` whose local +y points along `dir`. */
export const Along: React.FC<{at: V3; dir: V3; children: React.ReactNode}> = ({at, dir, children}) => (
  <group position={at} quaternion={quatTo(new THREE.Vector3(...dir))}>
    {children}
  </group>
);

/** Arrow head (cone) at the end of a polyline, pointing along its last segment. */
export const Head: React.FC<{from: V3; to: V3; r: number; h: number; children: React.ReactNode}> = ({from, to, r, h, children}) => (
  <Along at={to} dir={[to[0] - from[0], to[1] - from[1], to[2] - from[2]]}>
    <mesh position={[0, h / 2 - 0.02, 0]}>
      <coneGeometry args={[r, h, 24]} />
      {children}
    </mesh>
  </Along>
);
