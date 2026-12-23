import React from 'react';
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {
  Accent, Along, NAVY, boltShape, CORAL, extrude, Glass, Glow, Gold, GOLD, GREEN, Head, lathe, Navy, P, Plastic, poly, puck,
  Rod, roundRect, Silver, starPts, Tube, useAccent, useGeo, V3, White, WHITE,
} from './parts';

/**
 * Every model is authored in world units inside the box x ∈ [-1.35, 1.35], y ∈ [-1.3, 1.3],
 * centred on the origin (the sample bolt is 2.7 units tall). Motion inside a model is a pure function of t.
 */
export type ModelProps = {t: number};
export type ModelDef = {
  C: React.FC<ModelProps>;
  /** Extra forward tilt (rad, about x) so top faces show, for models that lie flat. */
  tilt?: number;
};

const HALF_PI = Math.PI / 2;
const FACE: V3 = [HALF_PI, 0, 0]; // turns a y-axis lathe/puck to face the camera

/* ---------------- shared bits ---------------- */

const Check: React.FC<{s?: number; z: number; r?: number; children?: React.ReactNode}> = ({s = 1, z, r = 0.07, children}) => (
  <Rod pts={[[-0.3 * s, 0.02 * s, z], [-0.08 * s, -0.22 * s, z], [0.34 * s, 0.24 * s, z]]} r={r}>
    {children ?? <Navy />}
  </Rod>
);

const leafShape = (w: number, len: number) => {
  const s = new THREE.Shape();
  s.moveTo(0, 0);
  s.bezierCurveTo(-w, len * 0.25, -w, len * 0.75, 0, len);
  s.bezierCurveTo(w, len * 0.75, w, len * 0.25, 0, 0);
  return s;
};

/** Stylised person: sphere head on a rounded bust. Origin at the bust's base centre. */
const Person: React.FC<{k: number; children: React.ReactNode}> = ({k, children}) => {
  const body = useGeo(() => lathe([[0, 0], [0.5, 0], [0.54, 0.06], [0.53, 0.32], [0.48, 0.52], [0.36, 0.68], [0.2, 0.75], [0, 0.76]], 40));
  return (
    <group scale={k}>
      <mesh geometry={body}>{children}</mesh>
      <mesh position={[0, 1.08, 0]}>
        <sphereGeometry args={[0.29, 32, 24]} />
        {children}
      </mesh>
    </group>
  );
};

/* ---------------- models ---------------- */

const Bolt: React.FC<ModelProps> = () => {
  const g = useGeo(() => {
    const gg = new THREE.ExtrudeGeometry(boltShape(), {depth: 0.46, bevelEnabled: true, bevelThickness: 0.11, bevelSize: 0.1, bevelSegments: 8, curveSegments: 4});
    gg.center();
    return gg;
  });
  return (
    <mesh geometry={g} scale={0.8}>
      <Gold />
    </mesh>
  );
};

const Star: React.FC<ModelProps> = () => {
  const g = useGeo(() => extrude(poly(starPts(1.35, 0.62)), 0.32, 0.16, 6));
  return (
    <mesh geometry={g} position={[0, -0.12, 0]}>
      <Gold />
    </mesh>
  );
};

const Heart: React.FC<ModelProps> = ({t}) => {
  const g = useGeo(() => {
    const s = new THREE.Shape();
    s.moveTo(0, -1.05);
    s.bezierCurveTo(-0.3, -0.75, -1.3, -0.2, -1.3, 0.42);
    s.bezierCurveTo(-1.3, 0.95, -0.9, 1.18, -0.62, 1.18);
    s.bezierCurveTo(-0.28, 1.18, -0.06, 0.95, 0, 0.72);
    s.bezierCurveTo(0.06, 0.95, 0.28, 1.18, 0.62, 1.18);
    s.bezierCurveTo(0.9, 1.18, 1.3, 0.95, 1.3, 0.42);
    s.bezierCurveTo(1.3, -0.2, 0.3, -0.75, 0, -1.05);
    return extrude(s, 0.34, 0.2, 6);
  });
  const beat = Math.pow(Math.max(0, Math.sin(t * 2.6)), 6);
  return (
    <mesh geometry={g} position={[0, -0.07, 0]} scale={1 + 0.05 * beat}>
      <Gold />
    </mesh>
  );
};

const Trophy: React.FC<ModelProps> = () => {
  const cup = useGeo(() => lathe([[0.1, -0.36], [0.3, -0.3], [0.52, -0.16], [0.7, 0.08], [0.8, 0.4], [0.84, 0.8], [0.86, 1.12], [0.82, 1.16], [0.78, 1.04], [0, 1.0]]));
  const base = useGeo(() => puck(0.74, 0.3, 0.08));
  const disc = useGeo(() => puck(0.66, 0.12, 0.04));
  const collar = useGeo(() => puck(0.38, 0.18, 0.06));
  const badge = useGeo(() => puck(0.36, 0.12, 0.04));
  return (
    <group position={[0, -0.02, 0]}>
      <mesh geometry={cup}>
        <Gold side={THREE.DoubleSide} />
      </mesh>
      <mesh position={[0, 1.12, 0]} rotation={[HALF_PI, 0, 0]}>
        <torusGeometry args={[0.85, 0.06, 12, 64]} />
        <Gold />
      </mesh>
      {[1, -1].map((sx) => (
        <mesh key={sx} position={[0.8 * sx, 0.6, 0]} rotation={[0, 0, sx > 0 ? -Math.PI * 0.62 : Math.PI * 0.38]}>
          <torusGeometry args={[0.34, 0.085, 14, 40, Math.PI * 1.24]} />
          <Gold />
        </mesh>
      ))}
      <mesh position={[0, -0.55, 0]}>
        <cylinderGeometry args={[0.13, 0.13, 0.42, 24]} />
        <Gold />
      </mesh>
      <mesh geometry={collar} position={[0, -0.82, 0]}>
        <Accent />
      </mesh>
      <mesh geometry={disc} position={[0, -0.95, 0]}>
        <Gold />
      </mesh>
      <mesh geometry={base} position={[0, -1.15, 0]}>
        <Navy />
      </mesh>
      <group position={[0, 0.5, 0]}>
        <mesh geometry={badge} position={[0, 0, 0.78]} rotation={FACE}>
          <Accent />
        </mesh>
        <mesh position={[0, 0, 0.84]}>
          <torusGeometry args={[0.36, 0.045, 12, 48]} />
          <Silver />
        </mesh>
        <Check z={0.88} s={0.7} r={0.055} />
      </group>
    </group>
  );
};

const Gear: React.FC<ModelProps> = ({t}) => {
  const gear = useGeo(() => {
    const n = 9;
    const pts: P[] = [];
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      const w = (Math.PI * 2) / n;
      [[-0.5, 0.98], [-0.3, 1.25], [0.05, 1.25], [0.25, 0.98]].forEach(([f, r]) => pts.push([Math.cos(a + f * w) * r, Math.sin(a + f * w) * r]));
    }
    return extrude(poly(pts), 0.28, 0.07);
  });
  const hub = useGeo(() => puck(0.74, 0.14, 0.05));
  const arrow = useGeo(() => extrude(poly([[0, 0.66], [-0.46, 0.1], [-0.18, 0.1], [-0.18, -0.6], [0.18, -0.6], [0.18, 0.1], [0.46, 0.1]]), 0.14, 0.06));
  return (
    <group>
      <mesh geometry={gear} rotation={[0, 0, t * 0.35]}>
        <Gold />
      </mesh>
      <mesh geometry={hub} position={[0, 0, 0.2]} rotation={FACE}>
        <Navy />
      </mesh>
      <mesh geometry={arrow} position={[0, 0.02, 0.4]}>
        <Accent glow={0.15} />
      </mesh>
    </group>
  );
};

const Bulb: React.FC<ModelProps> = ({t}) => {
  const glass = useGeo(() => {
    const pts: P[] = [[0.34, -0.5], [0.38, -0.36]];
    for (let i = 0; i <= 14; i++) {
      const a = -Math.PI / 4 + (i / 14) * (Math.PI * 0.75);
      pts.push([Math.cos(a) * 0.84, 0.36 + Math.sin(a) * 0.84]);
    }
    pts[pts.length - 1][0] = 0;
    return lathe(pts);
  });
  const cap = useGeo(() => puck(0.22, 0.16, 0.06));
  const pulse = 0.35 + 0.08 * Math.sin(t * 2.2);
  return (
    <group position={[0, 0.05, 0]}>
      <mesh geometry={glass}>
        <Plastic c="#FFD84A" glow={pulse} rough={0.18} />
      </mesh>
      <mesh position={[0, -0.78, 0]}>
        <cylinderGeometry args={[0.36, 0.33, 0.56, 32]} />
        <Silver />
      </mesh>
      {[-0.6, -0.76, -0.92].map((y) => (
        <mesh key={y} position={[0, y, 0]} rotation={[HALF_PI, 0, 0]}>
          <torusGeometry args={[0.36, 0.05, 10, 40]} />
          <Silver />
        </mesh>
      ))}
      <mesh geometry={cap} position={[0, -1.12, 0]}>
        <Navy />
      </mesh>
      <Tube pts={[[-0.2, -0.25, 0.55], [-0.12, 0.0, 0.62], [0, -0.12, 0.64], [0.12, 0.0, 0.62], [0.2, -0.25, 0.55]]} r={0.05}>
        <Glow c="#FFF6D8" />
      </Tube>
    </group>
  );
};

const Leaf: React.FC<ModelProps> = () => {
  const leaf = useGeo(() => extrude(leafShape(1.05, 2.4), 0.12, 0.12));
  const bolt = useGeo(() => extrude(boltShape(), 0.3, 0.08));
  return (
    <group rotation={[0, 0, -0.55]} position={[0.08, 0.02, 0]}>
      <group position={[0, -1.25, 0]}>
        <mesh geometry={leaf}>
          <Plastic c={GREEN} />
        </mesh>
        <Tube pts={[[0, -0.28, 0.0], [0, 0.05, 0.12], [0, 0.42, 0.24]]} r={0.06} seg={16}>
          <Plastic c="#2E9E52" />
        </Tube>
      </group>
      <mesh geometry={bolt} position={[0.0, 0.0, 0.42]} rotation={[0, 0, 0.55]} scale={0.44}>
        <Gold glow={0.4} />
      </mesh>
    </group>
  );
};

const Sprout: React.FC<ModelProps> = ({t}) => {
  const pot = useGeo(() => lathe([[0, -1.25], [0.46, -1.25], [0.52, -1.2], [0.66, -0.3], [0, -0.3]]));
  const rim = useGeo(() => puck(0.78, 0.26, 0.08));
  const soil = useGeo(() => puck(0.66, 0.06, 0.02));
  const leaf = useGeo(() => extrude(leafShape(0.42, 0.95), 0.06, 0.06));
  const sway = Math.sin(t * 1.6) * 0.05;
  return (
    <group position={[0, 0.0, 0]}>
      <mesh geometry={pot}>
        <Gold />
      </mesh>
      <mesh geometry={rim} position={[0, -0.24, 0]}>
        <Accent />
      </mesh>
      <mesh geometry={soil} position={[0, -0.09, 0]}>
        <Plastic c="#4A2E25" rough={0.7} />
      </mesh>
      <group rotation={[0, 0, sway]} position={[0, -0.1, 0]}>
        <Tube pts={[[0, 0, 0], [0.04, 0.3, 0], [-0.02, 0.6, 0], [0, 0.8, 0]]} r={0.07}>
          <Plastic c={GREEN} />
        </Tube>
        <mesh geometry={leaf} position={[0, 0.72, 0]} rotation={[0, 0, 0.95]} scale={[1, 1.05, 1]}>
          <Plastic c={GREEN} />
        </mesh>
        <mesh geometry={leaf} position={[0, 0.76, 0]} rotation={[0, 0, -0.75]} scale={[1.05, 1.25, 1]}>
          <Plastic c="#5ED47E" />
        </mesh>
      </group>
    </group>
  );
};

const Robot: React.FC<ModelProps> = ({t}) => {
  const head = useGeo(() => extrude(roundRect(1.9, 1.45, 0.42), 0.9, 0.15, 6));
  const visor = useGeo(() => extrude(roundRect(1.5, 0.92, 0.34), 0.04, 0.05));
  const eye = useGeo(() => extrude(roundRect(0.24, 0.36, 0.12), 0.04, 0.04));
  const ear = useGeo(() => puck(0.24, 0.22, 0.06));
  const blink = Math.sin(t * 1.3) > 0.985 ? 0.15 : 1;
  return (
    <group position={[0, -0.12, 0]}>
      <mesh geometry={head}>
        <Gold />
      </mesh>
      <mesh geometry={visor} position={[0, -0.02, 0.62]}>
        <Navy />
      </mesh>
      {[-0.34, 0.34].map((x) => (
        <mesh key={x} geometry={eye} position={[x, 0.07, 0.72]} scale={[1, blink, 1]}>
          <Accent glow={0.7} />
        </mesh>
      ))}
      <Rod pts={[[-0.22, -0.22, 0.72], [-0.1, -0.29, 0.72], [0.1, -0.29, 0.72], [0.22, -0.22, 0.72]]} r={0.04}>
        <Accent glow={0.7} />
      </Rod>
      {[-1, 1].map((s) => (
        <mesh key={s} geometry={ear} position={[1.08 * s, -0.05, 0]} rotation={[0, 0, HALF_PI]}>
          <Accent />
        </mesh>
      ))}
      <Rod pts={[[0, 0.8, 0], [0, 1.12, 0]]} r={0.05}>
        <Silver />
      </Rod>
      <mesh position={[0, 1.24, 0]}>
        <sphereGeometry args={[0.15, 24, 16]} />
        <Accent glow={0.5} />
      </mesh>
    </group>
  );
};

const letterA = () =>
  poly(
    [[-0.27, -0.32], [-0.08, 0.32], [0.08, 0.32], [0.27, -0.32], [0.13, -0.32], [0.09, -0.18], [-0.09, -0.18], [-0.13, -0.32]],
    [[[-0.055, -0.06], [0.055, -0.06], [0, 0.14]]],
  );

const Chip: React.FC<ModelProps> = ({t}) => {
  const body = useGeo(() => extrude(roundRect(1.7, 1.7, 0.24), 0.24, 0.07));
  const plate = useGeo(() => extrude(roundRect(1.12, 1.12, 0.16), 0.05, 0.04));
  const pin = useGeo(() => extrude(roundRect(0.14, 0.36, 0.05), 0.08, 0.025));
  const A = useGeo(() => extrude(letterA(), 0.08, 0.025, 3));
  const I = useGeo(() => extrude(roundRect(0.13, 0.64, 0.02), 0.08, 0.025, 3));
  const pins: {p: V3; r: number}[] = [];
  [-0.6, -0.3, 0, 0.3, 0.6].forEach((o) => {
    pins.push({p: [o, 0.98, 0], r: 0}, {p: [o, -0.98, 0], r: 0}, {p: [0.98, o, 0], r: HALF_PI}, {p: [-0.98, o, 0], r: HALF_PI});
  });
  return (
    <group>
      <mesh geometry={body}>
        <Plastic c="#2A3070" />
      </mesh>
      {pins.map(({p, r}, i) => (
        <mesh key={i} geometry={pin} position={p} rotation={[0, 0, r]}>
          <Gold />
        </mesh>
      ))}
      <mesh geometry={plate} position={[0, 0, 0.2]}>
        <Gold />
      </mesh>
      <mesh geometry={A} position={[-0.15, 0, 0.3]} scale={1.05}>
        <Navy />
      </mesh>
      <mesh geometry={I} position={[0.27, 0, 0.3]}>
        <Navy />
      </mesh>
      <mesh position={[-0.66, 0.66, 0.2]}>
        <sphereGeometry args={[0.06, 16, 12]} />
        <Accent glow={0.4 + 0.4 * Math.max(0, Math.sin(t * 3))} />
      </mesh>
    </group>
  );
};

const Book3: React.FC<{w: number; h: number; d: number; children: React.ReactNode}> = ({w, h, d, children}) => {
  const cover = useGeo(() => extrude(roundRect(w, h, 0.06), d, 0.03, 2));
  const pages = useGeo(() => extrude(roundRect(w - 0.12, h * 0.62, 0.02), d - 0.02, 0.0));
  return (
    <group>
      <mesh geometry={cover}>{children}</mesh>
      <mesh geometry={pages} position={[0.04, 0, 0.04]}>
        <White />
      </mesh>
    </group>
  );
};

const Cap: React.FC<ModelProps> = ({t}) => {
  const board = useGeo(() => extrude(roundRect(1.7, 1.7, 0.08), 0.06, 0.03));
  const skull = useGeo(() => lathe([[0, -0.3], [0.56, -0.3], [0.6, -0.26], [0.62, 0.05], [0, 0.05]]));
  const swing = Math.sin(t * 1.8) * 0.12;
  return (
    <group position={[0, 0.42, 0]} scale={1.22}>
      <group position={[0, -0.95, 0]}>
        <Book3 w={2.2} h={0.36} d={1.3}>
          <Accent />
        </Book3>
      </group>
      <group position={[0.05, -0.6, 0]} rotation={[0, 0.12, 0]}>
        <Book3 w={1.95} h={0.32} d={1.2}>
          <Plastic c="#7C5CFF" />
        </Book3>
      </group>
      <group position={[0, -0.1, 0]} rotation={[0, 0, 0.06]}>
        <mesh geometry={skull}>
          <Navy />
        </mesh>
        <mesh geometry={board} position={[0, 0.1, 0]} rotation={[HALF_PI, 0, Math.PI / 4]}>
          <Navy />
        </mesh>
        <mesh position={[0, 0.17, 0]}>
          <sphereGeometry args={[0.08, 16, 12]} />
          <Gold />
        </mesh>
        <group position={[1.15, 0.15, 0.1]} rotation={[0, 0, swing]}>
          <Rod pts={[[0, 0, 0], [0.02, -0.5, 0]]} r={0.035}>
            <Gold />
          </Rod>
          <mesh position={[0.02, -0.66, 0]}>
            <cylinderGeometry args={[0.04, 0.12, 0.3, 16]} />
            <Gold />
          </mesh>
        </group>
        <Rod pts={[[0, 0.17, 0], [1.15, 0.15, 0.1]]} r={0.03}>
          <Gold />
        </Rod>
      </group>
    </group>
  );
};

/** One half of an open book: page block bent upward from the spine, x from 0 to ±w. */
const bentPage = (w: number, h: number, d: number, dir: 1 | -1, lift: number) => {
  const g = new THREE.BoxGeometry(w, h, d, 18, 1, 1);
  g.translate((w / 2) * dir, 0, 0);
  const pos = g.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const u = Math.abs(pos.getX(i)) / w;
    pos.setZ(i, pos.getZ(i) + lift * Math.sin(Math.PI * Math.pow(u, 0.7)));
  }
  g.computeVertexNormals();
  return g;
};
const pageZ = (u: number, lift: number) => lift * Math.sin(Math.PI * Math.pow(u, 0.7));

const Book: React.FC<ModelProps> = () => {
  const W = 1.18;
  const H = 1.6;
  const lift = 0.22;
  const pages = useGeo(() => [bentPage(W, H, 0.1, 1, lift), bentPage(W, H, 0.1, -1, lift)]);
  const cover = useGeo(() => extrude(roundRect(W + 0.12, H + 0.16, 0.06, (W + 0.12) / 2, 0), 0.06, 0.03));
  const lines = [0.5, 0.28, 0.06, -0.16, -0.38].map((y) => y);
  return (
    <group position={[0, 0, 0]} rotation={[-0.12, 0, 0]}>
      {[1, -1].map((s, k) => (
        <group key={s} rotation={[0, 0.2 * s, 0]}>
          <mesh geometry={cover} position={[0, 0, -0.1]} scale={[s, 1, 1]}>
            <Accent side={THREE.DoubleSide} />
          </mesh>
          <mesh geometry={pages[k]}>
            <White />
          </mesh>
          {lines.map((y, i) => {
            const len = i === lines.length - 1 ? 0.5 : 0.8;
            const pts: V3[] = Array.from({length: 6}, (_, j) => {
              const u = 0.14 + (j / 5) * len;
              return [u * W * s, y, 0.06 + pageZ(u, lift)];
            });
            return (
              <Tube key={i} pts={pts} r={0.028} seg={24}>
                <Plastic c="#A79FD6" rough={0.5} />
              </Tube>
            );
          })}
        </group>
      ))}
      <Rod pts={[[0, -H / 2, -0.04], [0, H / 2, -0.04]]} r={0.06}>
        <Gold />
      </Rod>
    </group>
  );
};

const Target: React.FC<ModelProps> = ({t}) => {
  const rings = useGeo(() => [puck(1.22, 0.16, 0.06), puck(1.0, 0.22, 0.06), puck(0.74, 0.28, 0.06), puck(0.48, 0.34, 0.06), puck(0.22, 0.4, 0.06)]);
  const fin = useGeo(() => extrude(poly([[0, 0], [0.2, -0.08], [0.2, 0.3], [0, 0.42]]), 0.02, 0.02));
  const d: V3 = [0.5, 0.42, 1];
  const n = Math.hypot(...d);
  const L = 1.55;
  const tip: V3 = [0, 0, 0.12];
  const end: V3 = [tip[0] + (d[0] / n) * L, tip[1] + (d[1] / n) * L, tip[2] + (d[2] / n) * L];
  const quiver = Math.sin(t * 9) * Math.exp(-((t % 4) * 1.5)) * 0.04;
  const mats = [<Gold key="g" />, <White key="w" />, <Accent key="a" />, <White key="w2" />, <Accent key="a2" />];
  return (
    <group position={[-0.1, -0.05, 0]}>
      {rings.map((g, i) => (
        <mesh key={i} geometry={g} rotation={FACE}>
          {mats[i]}
        </mesh>
      ))}
      <group rotation={[quiver, -quiver, 0]}>
        <Rod pts={[tip, end]} r={0.05}>
          <Navy />
        </Rod>
        <Along at={end} dir={d}>
          {[0, 1, 2].map((k) => (
            <mesh key={k} geometry={fin} rotation={[0, (k * Math.PI * 2) / 3, 0]} position={[0, -0.36, 0]}>
              <Accent />
            </mesh>
          ))}
        </Along>
      </group>
    </group>
  );
};

const shieldShape = (k: number) => {
  const s = new THREE.Shape();
  s.moveTo(0, 1.22 * k);
  s.quadraticCurveTo(0.55 * k, 0.95 * k, 1.05 * k, 0.98 * k);
  s.lineTo(1.02 * k, 0.1 * k);
  s.bezierCurveTo(0.95 * k, -0.6 * k, 0.45 * k, -1.0 * k, 0, -1.25 * k);
  s.bezierCurveTo(-0.45 * k, -1.0 * k, -0.95 * k, -0.6 * k, -1.02 * k, 0.1 * k);
  s.lineTo(-1.05 * k, 0.98 * k);
  s.quadraticCurveTo(-0.55 * k, 0.95 * k, 0, 1.22 * k);
  return s;
};

const Shield: React.FC<ModelProps> = () => {
  const outer = useGeo(() => extrude(shieldShape(1), 0.28, 0.12, 5));
  const inner = useGeo(() => extrude(shieldShape(0.76), 0.06, 0.05));
  return (
    <group position={[0, 0.0, 0]}>
      <mesh geometry={outer}>
        <Gold />
      </mesh>
      <mesh geometry={inner} position={[0, 0.0, 0.26]}>
        <Accent />
      </mesh>
      <Check z={0.4} s={1.55} r={0.11} />
    </group>
  );
};

const Medal: React.FC<ModelProps> = () => {
  const disc = useGeo(() => puck(0.82, 0.22, 0.08));
  const inner = useGeo(() => puck(0.6, 0.06, 0.02));
  const star = useGeo(() => extrude(poly(starPts(0.44, 0.2)), 0.06, 0.06));
  const strip = useGeo(() => extrude(poly([[-0.24, -0.75], [0.24, -0.75], [0.24, 0.75], [0, 0.6], [-0.24, 0.75]]), 0.05, 0.03));
  const stripe = useGeo(() => extrude(roundRect(0.1, 1.3, 0.04), 0.02, 0.02));
  return (
    <group position={[0, -0.02, 0]}>
      {[-1, 1].map((s) => (
        <group key={s} position={[0.3 * s, 0.48, -0.18]} rotation={[0, 0, -0.32 * s]}>
          <mesh geometry={strip}>
            <Accent />
          </mesh>
          <mesh geometry={stripe} position={[0, 0, 0.06]}>
            <Navy />
          </mesh>
        </group>
      ))}
      <group position={[0, -0.42, 0]}>
        <mesh geometry={disc} rotation={FACE}>
          <Gold />
        </mesh>
        <mesh geometry={inner} position={[0, 0, 0.12]} rotation={FACE}>
          <Navy />
        </mesh>
        <mesh position={[0, 0, 0.1]}>
          <torusGeometry args={[0.68, 0.035, 10, 64]} />
          <Gold />
        </mesh>
        <mesh geometry={star} position={[0, -0.02, 0.2]}>
          <Gold glow={0.45} />
        </mesh>
      </group>
    </group>
  );
};

const Magnifier: React.FC<ModelProps> = () => {
  const lens = useGeo(() => puck(0.66, 0.06, 0.02));
  const c: V3 = [-0.25, 0.28, 0];
  return (
    <group position={[0, -0.02, 0]}>
      <mesh position={c}>
        <torusGeometry args={[0.7, 0.15, 20, 64]} />
        <Gold />
      </mesh>
      <mesh geometry={lens} position={c} rotation={FACE}>
        <Glass c="#BFE7FF" opacity={0.38} />
      </mesh>
      <Tube pts={[[c[0] - 0.42, c[1] + 0.05, 0.06], [c[0] - 0.32, c[1] + 0.33, 0.06], [c[0] - 0.08, c[1] + 0.45, 0.06]]} r={0.04} seg={20}>
        <Glow c="#FFFFFF" opacity={0.75} />
      </Tube>
      <Rod pts={[[0.31, -0.3, 0], [0.44, -0.43, 0]]} r={0.19}>
        <Gold />
      </Rod>
      <Rod pts={[[0.5, -0.49, 0], [1.0, -0.99, 0]]} r={0.16}>
        <Accent />
      </Rod>
    </group>
  );
};

const Question: React.FC<ModelProps> = () => (
  <group position={[0, -0.08, 0]}>
    <Tube pts={[[-0.6, 0.62, 0], [-0.48, 0.98, 0], [-0.1, 1.2, 0], [0.34, 1.14, 0], [0.6, 0.84, 0], [0.54, 0.46, 0], [0.2, 0.18, 0], [0.02, -0.04, 0], [0, -0.32, 0]]} r={0.21} seg={96}>
      <Gold />
    </Tube>
    <mesh position={[0, -0.92, 0]}>
      <sphereGeometry args={[0.25, 32, 24]} />
      <Gold />
    </mesh>
  </group>
);

const Chart: React.FC<{up: boolean}> = ({up}) => {
  const base = useGeo(() => extrude(roundRect(2.4, 0.16, 0.07), 0.8, 0.04));
  const hs = up ? [0.55, 0.9, 1.25, 1.6] : [1.6, 1.25, 0.9, 0.55];
  const bars = useGeo(() => hs.map((h) => extrude(roundRect(0.38, h, 0.08, 0, h / 2), 0.38, 0.05)));
  const xs = [-0.78, -0.26, 0.26, 0.78];
  const line: V3[] = up
    ? [[-1.05, -0.4, 0.5], [-0.42, 0.08, 0.5], [0.05, -0.14, 0.5], [0.78, 0.8, 0.5]]
    : [[-1.0, 1.0, 0.5], [-0.38, 0.36, 0.5], [0.08, 0.56, 0.5], [0.86, -0.3, 0.5]];
  const arrowMat = up ? <Gold glow={0.4} /> : <Plastic c={CORAL} glow={0.15} />;
  return (
    <group position={[0, 0.15, 0]}>
      <mesh geometry={base} position={[0, -1.1, 0]}>
        <Navy />
      </mesh>
      {bars.map((g, i) => (
        <mesh key={i} geometry={g} position={[xs[i], -1.02, 0]}>
          <Accent />
        </mesh>
      ))}
      <Rod pts={line} r={0.075}>
        {arrowMat}
      </Rod>
      <Head from={line[2]} to={line[3]} r={0.21} h={0.38}>
        {arrowMat}
      </Head>
    </group>
  );
};
const ChartUp: React.FC<ModelProps> = () => <Chart up />;
const ChartDown: React.FC<ModelProps> = () => <Chart up={false} />;

const Rocket: React.FC<ModelProps> = ({t}) => {
  const body = useGeo(() => lathe([[0, -0.85], [0.36, -0.85], [0.44, -0.55], [0.48, -0.1], [0.46, 0.3], [0.4, 0.5], [0, 0.5]]));
  const nose = useGeo(() => lathe([[0, 0.48], [0.4, 0.48], [0.34, 0.75], [0.2, 0.98], [0, 1.1]]));
  const fin = useGeo(() => extrude(poly([[0, 0.25], [0.42, -0.2], [0.46, -0.62], [0, -0.38]]), 0.06, 0.05));
  const nozzle = useGeo(() => puck(0.3, 0.16, 0.05));
  const flameO = useGeo(() => lathe([[0, -0.75], [0.12, -0.5], [0.26, -0.18], [0.27, 0], [0, 0]], 32));
  const flameI = useGeo(() => lathe([[0, -0.5], [0.08, -0.32], [0.16, -0.1], [0.17, 0], [0, 0]], 32));
  const fl = 1 + 0.16 * Math.sin(t * 23) + 0.1 * Math.sin(t * 37 + 1.3);
  const fw = 1 + 0.06 * Math.sin(t * 29 + 0.7);
  return (
    <group rotation={[0, 0, -0.72]} position={[0.02, -0.05, 0]}>
      <group position={[0, 0.25, 0]}>
        <mesh geometry={body}>
          <Gold />
        </mesh>
        <mesh geometry={nose}>
          <Accent />
        </mesh>
        <mesh position={[0, 0.12, 0.43]}>
          <torusGeometry args={[0.18, 0.05, 12, 40]} />
          <Silver />
        </mesh>
        <mesh position={[0, 0.12, 0.42]} rotation={FACE}>
          <cylinderGeometry args={[0.17, 0.17, 0.06, 32]} />
          <Plastic c="#2C3D8F" glow={0.1} rough={0.1} />
        </mesh>
        {[HALF_PI, -HALF_PI, 0].map((a) => (
          <group key={a} rotation={[0, a, 0]}>
            <mesh geometry={fin} position={[0, -0.45, 0.36]} rotation={[0, -HALF_PI, 0]}>
              <Accent />
            </mesh>
          </group>
        ))}
        <mesh geometry={nozzle} position={[0, -0.9, 0]}>
          <Navy />
        </mesh>
        <group position={[0, -0.96, 0]} scale={[fw, fl, fw]}>
          <mesh geometry={flameO}>
            <Glow c="#FF8A3D" opacity={0.92} />
          </mesh>
          <mesh geometry={flameI} position={[0, 0, 0.02]}>
            <Glow c="#FFE7A0" />
          </mesh>
        </group>
      </group>
    </group>
  );
};

const HG = [[-1.06, 0.38], [-0.86, 0.55], [-0.5, 0.52], [-0.2, 0.3], [-0.05, 0.08], [0.05, 0.08], [0.2, 0.3], [0.5, 0.52], [0.86, 0.55], [1.06, 0.38]] as const;
const hgR = (y: number) => {
  for (let i = 1; i < HG.length; i++) {
    const [y0, r0] = HG[i - 1];
    const [y1, r1] = HG[i];
    if (y <= y1) return r0 + ((r1 - r0) * (y - y0)) / (y1 - y0);
  }
  return HG[HG.length - 1][1];
};

const Hourglass: React.FC<ModelProps> = ({t}) => {
  const glass = useGeo(() => lathe(HG.map(([y, r]) => [r, y] as P)));
  const cap = useGeo(() => puck(0.72, 0.16, 0.06));
  const f = 0.2 + 0.6 * Math.min(1, Math.max(0, t / 12));
  const q = Math.round(f * 200) / 200;
  const sand = React.useMemo(() => {
    const top = 0.92 - q * 0.82;
    const tp: P[] = [[0, 0.05]];
    for (let i = 0; i <= 10; i++) {
      const y = 0.05 + ((top - 0.05) * i) / 10;
      tp.push([hgR(y) * 0.86, y]);
    }
    tp.push([0, top]);
    const lvl = -0.98 + 0.08 + q * 0.5;
    const bp: P[] = [[0, -0.98]];
    for (let i = 0; i <= 10; i++) {
      const y = -0.98 + ((lvl + 0.98) * i) / 10;
      bp.push([hgR(y) * 0.86, y]);
    }
    bp.push([0, lvl + 0.16]);
    return {top: lathe(tp, 40), bot: lathe(bp, 40), lvl};
  }, [q]);
  return (
    <group>
      <mesh geometry={sand.top}>
        <Accent glow={0.12} side={THREE.DoubleSide} />
      </mesh>
      <mesh geometry={sand.bot}>
        <Accent glow={0.12} side={THREE.DoubleSide} />
      </mesh>
      <mesh position={[0, (0.05 + sand.lvl + 0.16) / 2, 0]}>
        <cylinderGeometry args={[0.025, 0.025, 0.05 - sand.lvl - 0.16, 8]} />
        <Accent glow={0.3} />
      </mesh>
      <mesh geometry={glass}>
        <Glass opacity={0.26} />
      </mesh>
      {[1.14, -1.14].map((y) => (
        <mesh key={y} geometry={cap} position={[0, y, 0]}>
          <Gold />
        </mesh>
      ))}
      {[[0.64, -0.12], [-0.64, -0.12], [0, -0.66]].map(([x, z]) => (
        <Rod key={`${x}${z}`} pts={[[x, -1.08, z], [x, 1.08, z]]} r={0.055}>
          <Gold />
        </Rod>
      ))}
    </group>
  );
};

const Globe: React.FC<ModelProps> = ({t}) => {
  const lat = [-0.5, 0, 0.5];
  return (
    <group>
      <group rotation={[0.35, t * 0.3, 0.2]}>
        <mesh>
          <sphereGeometry args={[0.95, 48, 32]} />
          <Plastic c="#2E7BE6" glow={0.08} />
        </mesh>
        {[0, 1, 2, 3].map((k) => (
          <mesh key={k} rotation={[0, (k * Math.PI) / 4, 0]}>
            <torusGeometry args={[0.96, 0.022, 8, 64]} />
            <Gold />
          </mesh>
        ))}
        {lat.map((y) => (
          <mesh key={y} position={[0, y, 0]} rotation={[HALF_PI, 0, 0]}>
            <torusGeometry args={[Math.sqrt(0.96 * 0.96 - y * y), 0.022, 8, 64]} />
            <Gold />
          </mesh>
        ))}
      </group>
      <group rotation={[1.15, 0.25, -0.4]}>
        <mesh>
          <torusGeometry args={[1.28, 0.012, 6, 96]} />
          <Glow c="#FFF0C8" opacity={0.6} />
        </mesh>
        {[0, 1, 2, 3].map((k) => {
          const a = t * 0.7 + (k * Math.PI) / 2;
          return (
            <mesh key={k} position={[Math.cos(a) * 1.28, Math.sin(a) * 1.28, 0]}>
              <sphereGeometry args={[0.1, 20, 14]} />
              <Accent glow={0.6} />
            </mesh>
          );
        })}
      </group>
    </group>
  );
};

const Stairs: React.FC<ModelProps> = ({t}) => {
  const steps = useGeo(() => [0.45, 0.9, 1.35, 1.8].map((h) => extrude(roundRect(0.58, h, 0.08, 0, h / 2), 0.8, 0.05)));
  const flag = useGeo(() => extrude(poly([[0, 0], [0.58, -0.04], [0.5, -0.2], [0.58, -0.38], [0, -0.36]]), 0.04, 0.03));
  const xs = [-1.02, -0.4, 0.22, 0.84];
  const wave = Math.sin(t * 2.6) * 0.3;
  return (
    <group position={[-0.08, -0.05, 0]}>
      {steps.map((g, i) => (
        <mesh key={i} geometry={g} position={[xs[i], -1.2, 0]}>
          {i === 3 ? <Accent /> : <Gold />}
        </mesh>
      ))}
      <Rod pts={[[0.84, 0.6, 0], [0.84, 1.3, 0]]} r={0.04}>
        <Silver />
      </Rod>
      <mesh position={[0.84, 1.32, 0]}>
        <sphereGeometry args={[0.07, 16, 12]} />
        <Gold />
      </mesh>
      <mesh geometry={flag} position={[0.86, 1.26, 0]} rotation={[0, wave, 0]}>
        <Plastic c={CORAL} glow={0.1} side={THREE.DoubleSide} />
      </mesh>
    </group>
  );
};

const Team: React.FC<ModelProps> = () => {
  const acc = useAccent();
  return (
    <group position={[0, -0.75, 0]}>
      {[-1, 1].map((s) => (
        <group key={s} position={[0.78 * s, 0.12, -0.35]}>
          <Person k={0.95}>
            <Plastic c={acc} />
          </Person>
        </group>
      ))}
      <group position={[0, 0, 0.25]}>
        <Person k={1.2}>
          <Gold />
        </Person>
      </group>
    </group>
  );
};

const Mentor: React.FC<ModelProps> = ({t}) => {
  const pat = Math.sin(t * 2) * 0.03;
  return (
    <group position={[0, -0.85, 0]}>
      <group position={[-0.5, 0, 0]}>
        <Person k={1.3}>
          <Gold />
        </Person>
      </group>
      <group position={[0.62, 0, 0.1]}>
        <Person k={0.92}>
          <Accent />
        </Person>
      </group>
      <Tube pts={[[-0.02, 0.78, 0.2], [0.16, 0.86 + pat, 0.34], [0.36, 0.76 + pat, 0.4]]} r={0.12} seg={24}>
        <Gold />
      </Tube>
      <mesh position={[0.4, 0.72 + pat, 0.42]}>
        <sphereGeometry args={[0.16, 24, 16]} />
        <Gold />
      </mesh>
    </group>
  );
};

const TILE_COLORS = ['#6FE3B4', '#FF9F43', '#54A6FF', '#A66BFF'];
const Tiles: React.FC<ModelProps> = ({t}) => {
  const tile = useGeo(() => extrude(roundRect(1.04, 1.04, 0.24), 0.26, 0.09, 5));
  const pos: [number, number][] = [[-0.6, 0.6], [0.6, 0.6], [-0.6, -0.6], [0.6, -0.6]];
  return (
    <group>
      {pos.map(([x, y], i) => (
        <mesh key={i} geometry={tile} position={[x, y, 0.06 * Math.sin(t * 1.8 + i * 1.6)]}>
          <Plastic c={TILE_COLORS[i]} glow={0.06} />
        </mesh>
      ))}
    </group>
  );
};

const Clock: React.FC<ModelProps> = ({t}) => {
  const body = useGeo(() => puck(1.18, 0.32, 0.1));
  const face = useGeo(() => puck(0.98, 0.06, 0.02));
  const tick = useGeo(() => extrude(roundRect(0.07, 0.16, 0.03), 0.03, 0.015));
  const hourH = useGeo(() => extrude(roundRect(0.11, 0.5, 0.05, 0, 0.19), 0.04, 0.02));
  const minH = useGeo(() => extrude(roundRect(0.08, 0.74, 0.04, 0, 0.3), 0.04, 0.02));
  return (
    <group>
      <mesh geometry={body} rotation={FACE}>
        <Gold />
      </mesh>
      <mesh geometry={face} position={[0, 0, 0.15]} rotation={FACE}>
        <White />
      </mesh>
      {Array.from({length: 12}, (_, i) => {
        const a = (i / 12) * Math.PI * 2;
        return (
          <mesh key={i} geometry={tick} position={[Math.sin(a) * 0.78, Math.cos(a) * 0.78, 0.2]} rotation={[0, 0, -a]} scale={i % 3 ? [0.8, 0.7, 1] : [1.2, 1.2, 1]}>
            <Navy />
          </mesh>
        );
      })}
      <mesh geometry={hourH} position={[0, 0, 0.23]} rotation={[0, 0, -1.0 - t * 0.06]}>
        <Navy />
      </mesh>
      <mesh geometry={minH} position={[0, 0, 0.27]} rotation={[0, 0, -t * 0.7]}>
        <Navy />
      </mesh>
      <mesh position={[0, 0, 0.3]}>
        <sphereGeometry args={[0.09, 20, 14]} />
        <Accent glow={0.3} />
      </mesh>
    </group>
  );
};

const Coins: React.FC<ModelProps> = ({t}) => {
  const coin = useGeo(() => puck(0.66, 0.2, 0.07));
  const big = useGeo(() => puck(0.8, 0.2, 0.08));
  const star = useGeo(() => extrude(poly(starPts(0.36, 0.16)), 0.04, 0.04));
  const shine = (k: number) => 0.25 + 0.45 * Math.pow(Math.max(0, Math.sin(t * 2.2 - k * 0.7)), 8);
  return (
    <group position={[0, 0.5, 0]} scale={1.15}>
      {[0, 1, 2, 3, 4].map((k) => (
        <mesh key={k} geometry={coin} position={[-0.48 + (k % 2) * 0.04, -1.08 + k * 0.215, -0.25]}>
          <Gold glow={shine(k)} />
        </mesh>
      ))}
      <group position={[0.42, -0.35, 0.35]} rotation={[0, -0.25, -0.08]}>
        <mesh geometry={big} rotation={FACE}>
          <Gold glow={shine(5)} />
        </mesh>
        <mesh position={[0, 0, 0.1]}>
          <torusGeometry args={[0.62, 0.035, 10, 64]} />
          <Gold />
        </mesh>
        <mesh geometry={star} position={[0, -0.02, 0.12]}>
          <Gold glow={shine(5) + 0.15} />
        </mesh>
      </group>
    </group>
  );
};

const Clipboard: React.FC<ModelProps> = () => {
  const board = useGeo(() => extrude(roundRect(1.8, 2.3, 0.18), 0.12, 0.05));
  const paper = useGeo(() => extrude(roundRect(1.46, 1.86, 0.08), 0.02, 0.02));
  const clip = useGeo(() => extrude(roundRect(0.8, 0.32, 0.12), 0.12, 0.04));
  const box = useGeo(() => extrude(roundRect(0.3, 0.3, 0.07), 0.04, 0.03));
  const rows = [0.42, -0.1, -0.62];
  return (
    <group position={[0, -0.04, 0]}>
      <mesh geometry={board}>
        <Gold />
      </mesh>
      <mesh geometry={paper} position={[0, -0.1, 0.12]}>
        <White />
      </mesh>
      <mesh geometry={clip} position={[0, 1.08, 0.2]}>
        <Silver />
      </mesh>
      <mesh position={[0, 1.24, 0.2]}>
        <torusGeometry args={[0.13, 0.04, 10, 32]} />
        <Silver />
      </mesh>
      {rows.map((y, i) => (
        <group key={y} position={[0, y, 0]}>
          <mesh geometry={box} position={[-0.42, 0, 0.2]}>
            <Accent />
          </mesh>
          <group position={[-0.42, 0, 0]}>
            <Check z={0.29} s={0.42} r={0.04} />
          </group>
          <Rod pts={[[-0.12, 0.04, 0.17], [i === 1 ? 0.38 : 0.52, 0.04, 0.17]]} r={0.045}>
            <Plastic c="#A79FD6" rough={0.5} />
          </Rod>
        </group>
      ))}
    </group>
  );
};


// --- New Year / Christmas set (added 2026-12-23) ---
// seeded random numbers: the same shapes in every frame and every render
const rng = (seed: number) => () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;

const Satin: React.FC<{c: string; sheen?: number}> = ({c, sheen = 0.6}) => (
  <meshPhysicalMaterial color={c} roughness={0.38} metalness={0.15} sheen={sheen} sheenColor="#FFF4E0" sheenRoughness={0.4} clearcoat={0.3} envMapIntensity={0.7} />
);
const Wrap: React.FC<{c: string}> = ({c}) => <meshStandardMaterial color={c} roughness={0.55} metalness={0} envMapIntensity={0.5} />;
const WarmGold: React.FC<{glow?: number}> = ({glow = 0.15}) => (
  <meshStandardMaterial color="#E9B44C" metalness={0.85} roughness={0.28} envMapIntensity={1.3} emissive="#7a4a00" emissiveIntensity={glow} />
);
const Snow: React.FC = () => <meshStandardMaterial color="#FFFFFF" roughness={0.95} emissive="#DDE6FF" emissiveIntensity={0.18} />;

/** One wrapped box with a ribbon cross and a two-loop bow. */
const Present: React.FC<{w: number; h: number; d: number; paper: string; ribbon: 'gold' | string; bow?: number}> = ({w, h, d, paper, ribbon, bow = 1}) => {
  const box = useGeo(() => extrude(roundRect(w, h, 0.07), d, 0.04, 5));
  const rw = Math.min(w, d) * 0.17;
  const bandA = useGeo(() => extrude(roundRect(rw, h + 0.1, 0.02), d + 0.1, 0.015));
  const bandB = useGeo(() => extrude(roundRect(w + 0.1, h + 0.1, 0.02), rw, 0.015));
  const loop = useGeo(() => new THREE.TorusGeometry(0.26, 0.08, 18, 44));
  const tail = useGeo(() => extrude(poly([[-0.08, 0], [0.08, 0], [0.12, -0.42], [0, -0.35], [-0.12, -0.42]]), 0.04, 0.015));
  const R = () => (ribbon === 'gold' ? <WarmGold glow={0.1} /> : <meshPhysicalMaterial color={ribbon} roughness={0.3} clearcoat={0.6} envMapIntensity={0.6} />);
  return (
    <group>
      <mesh geometry={box}><Wrap c={paper} /></mesh>
      <mesh geometry={bandA}>{R()}</mesh>
      <mesh geometry={bandB}>{R()}</mesh>
      <group position={[0, h / 2 + 0.06, 0]} scale={bow}>
        {[-1, 1].map((k) => <group key={k} position={[0.22 * k, 0.14, 0]} rotation={[0.5, 0.25 * k, 0.6 * k]} scale={[1, 0.62, 0.8]}><mesh geometry={loop}>{R()}</mesh></group>)}
        {[-1, 1].map((k) => <mesh key={`t${k}`} geometry={tail} position={[0.06 * k, 0.02, 0.12]} rotation={[-1.1, 0, 0.5 * k]}>{R()}</mesh>)}
        <mesh position={[0, 0.06, 0]} scale={[0.11, 0.09, 0.1]}><sphereGeometry args={[1, 20, 14]} />{R()}</mesh>
      </group>
    </group>
  );
};

const Gift: React.FC<ModelProps> = ({t}) => {
  const sway = 0.16 * Math.sin(t * 1.2);
  return (
    <group position={[0, -0.2, 0]} rotation={[0.42, -0.45 + sway, 0]}>
      <group position={[-0.32, 0, -0.2]}><Present w={1.6} h={1.15} d={1.3} paper="#7A0A1E" ribbon="gold" bow={1.2} /></group>
      <group position={[0.8, -0.3, 0.75]} rotation={[0, 0.6, 0]}><Present w={0.85} h={0.56} d={0.75} paper="#0A4A2A" ribbon="#B0102A" bow={0.7} /></group>
    </group>
  );
};

const XmasTree: React.FC<ModelProps> = ({t}) => {
  const Y0 = -1.05, Y1 = 1.2;
  const env = (y: number) => 1.18 * Math.pow(Math.max(0, (Y1 - y) / (Y1 - Y0)), 0.95) * (0.92 + 0.08 * Math.cos((y - Y0) * 9));
  const {needles, snow, core} = useGeo(() => {
    const r = rng(7), nd: THREE.BufferGeometry[] = [], sn: THREE.BufferGeometry[] = [];
    const tuft = new THREE.ConeGeometry(1, 1, 7, 1); tuft.translate(0, 0.5, 0);
    const N = 520, col = new THREE.Color(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
    for (let i = 0; i < N; i++) {
      const u = Math.pow(i / N, 0.85), y = Y0 + u * (Y1 - Y0 - 0.1), a = i * 2.39996, R = env(y);
      const len = 0.22 + 0.2 * (R / 1.18) + 0.06 * r(), rad = len * (0.32 + 0.08 * r());
      const out = new THREE.Vector3(Math.sin(a), -0.35 - 0.2 * r(), Math.cos(a)).normalize();
      q.setFromUnitVectors(up, out);
      const at = new THREE.Vector3(Math.sin(a) * R * 0.62, y, Math.cos(a) * R * 0.62);
      m.compose(at, q, new THREE.Vector3(rad, len, rad));
      const g = tuft.clone().applyMatrix4(m);
      col.setHSL(0.36 + 0.03 * r(), 0.6 + 0.2 * r(), 0.07 + 0.06 * r() + 0.03 * u);
      const cs = new Float32Array(g.attributes.position.count * 3).map((_, k) => [col.r, col.g, col.b][k % 3]);
      g.setAttribute('color', new THREE.BufferAttribute(cs, 3)); nd.push(g);
      if (r() < 0.2 && R > 0.25) {   // snow resting on the upper side of the branch
        const s = new THREE.SphereGeometry(1, 8, 6);
        s.applyMatrix4(new THREE.Matrix4().compose(at.clone().add(out.clone().multiplyScalar(len * 0.55)).add(new THREE.Vector3(0, rad * 0.55, 0)), new THREE.Quaternion(), new THREE.Vector3(rad * 0.7, rad * 0.28, rad * 0.7)));
        sn.push(s);
      }
    }
    const c = new THREE.ConeGeometry(1.0, Y1 - Y0, 32); c.translate(0, (Y0 + Y1) / 2, 0);
    return {needles: mergeGeometries(nd), snow: mergeGeometries(sn), core: c};
  });
  const pick = (seed: number, n: number, lift: number) => { const r = rng(seed); return Array.from({length: n}, (_, i) => {
    const y = Y0 + 0.15 + r() * (Y1 - Y0 - 0.45), a = -1.4 + r() * 2.8, R = env(y) * 0.82 + lift;
    return {p: [Math.sin(a) * R, y, Math.cos(a) * R] as V3, i};
  }); };
  const lights = useGeo(() => pick(11, 46, 0.06));
  const balls = useGeo(() => pick(23, 16, 0.1));
  const star = useGeo(() => extrude(poly(starPts(0.3, 0.13)), 0.08, 0.05));
  const sway = 0.12 * Math.sin(t * 1.0);
  return (
    <group position={[0, -0.05, 0]} rotation={[0.1, sway, 0]}>
      <mesh position={[0, -1.32, 0]}><cylinderGeometry args={[0.36, 0.3, 0.42, 32]} /><meshStandardMaterial color="#7A1020" roughness={0.6} /></mesh>
      <mesh position={[0, -1.15, 0]}><cylinderGeometry args={[0.38, 0.38, 0.06, 32]} /><WarmGold /></mesh>
      <mesh geometry={core}><meshStandardMaterial color="#0B3F22" roughness={0.9} /></mesh>
      <mesh geometry={needles}><meshStandardMaterial vertexColors roughness={0.85} envMapIntensity={0.25} /></mesh>
      <mesh geometry={snow}><Snow /></mesh>
      {lights.map(({p, i}) => { const on = 0.5 + 0.5 * Math.sin(t * 3 + i * 2.3);
        return <mesh key={i} position={p} scale={0.035 + 0.012 * on}><sphereGeometry args={[1, 10, 8]} /><Glow c={i % 5 === 0 ? '#FFF6E0' : i % 3 ? '#FFC65A' : '#FF9A3C'} opacity={0.4 + 0.6 * on} /></mesh>; })}
      {balls.map(({p, i}) => <mesh key={i} position={p} scale={0.075 + (i % 3) * 0.015}><sphereGeometry args={[1, 24, 18]} />
        {i % 3 === 1 ? <WarmGold glow={0.1} /> : <meshPhysicalMaterial color={i % 3 ? '#B5122B' : '#D21F35'} roughness={0.12} metalness={0.3} clearcoat={1} clearcoatRoughness={0.05} envMapIntensity={1.2} />}</mesh>)}
      <group position={[0, Y1 + 0.18, 0]} rotation={[0, 0.5 * Math.sin(t * 0.8), 0]}>
        <mesh geometry={star} position={[0, 0, -0.04]}><meshStandardMaterial color="#E9A92E" metalness={0.9} roughness={0.22} envMapIntensity={1.3} emissive="#FF9800" emissiveIntensity={0.35 + 0.2 * Math.sin(t * 3)} /></mesh>
        <mesh scale={0.5 + 0.05 * Math.sin(t * 3)} position={[0, 0, -0.1]}><circleGeometry args={[1, 40]} /><Glow c="#FFD98A" opacity={0.18} /></mesh>
      </group>
    </group>
  );
};

/** Phone screen drawn once on a canvas: emergency badge, 1669, green call button. */
const callScreen = () => {
  const c = document.createElement('canvas'); c.width = 512; c.height = 1024; const g = c.getContext('2d')!;
  const bg = g.createLinearGradient(0, 0, 0, 1024); bg.addColorStop(0, '#1B2350'); bg.addColorStop(1, '#3A1530'); g.fillStyle = bg; g.fillRect(0, 0, 512, 1024);
  g.fillStyle = '#E3263A'; g.beginPath(); g.arc(256, 300, 105, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#FFFFFF'; g.fillRect(226, 230, 60, 140); g.fillRect(186, 270, 140, 60);
  g.font = 'bold 150px sans-serif'; g.textAlign = 'center'; g.fillText('1669', 256, 560);
  g.fillStyle = 'rgba(255,255,255,0.55)'; [0, 1, 2].forEach((i) => { g.beginPath(); g.arc(216 + i * 40, 640, 9, 0, Math.PI * 2); g.fill(); });
  g.fillStyle = '#2FBF5A'; g.beginPath(); g.arc(256, 850, 85, 0, Math.PI * 2); g.fill();
  g.strokeStyle = '#FFFFFF'; g.lineWidth = 30; g.lineCap = 'round'; g.beginPath(); g.arc(256, 850, 42, Math.PI * 0.85, Math.PI * 1.65); g.stroke();
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4; return tx;
};

const Phone: React.FC<ModelProps> = ({t}) => {
  const body = useGeo(() => extrude(roundRect(1.22, 2.4, 0.24), 0.14, 0.06, 8));
  const frame = useGeo(() => extrude([roundRect(1.3, 2.48, 0.27)], 0.1, 0.03, 6));
  const screen = useGeo(() => { const g = new THREE.ShapeGeometry(roundRect(1.1, 2.26, 0.17), 16); const p = g.attributes.position, uv = g.attributes.uv;
    for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 1.1 + 0.5, p.getY(i) / 2.26 + 0.5); return g; });
  const tex = useGeo(callScreen);
  const ring = useGeo(() => new THREE.TorusGeometry(0.19, 0.022, 10, 48));
  const arc = useGeo(() => new THREE.TorusGeometry(1, 0.05, 10, 40, Math.PI / 2.2));
  const pulse = (t * 0.9) % 1;
  const shake = 0.06 * Math.sin(t * 22) * Math.max(0, Math.sin(t * 2.2));
  return (
    <group position={[0, -0.05, 0]} rotation={[0.06, -0.25 + 0.22 * Math.sin(t * 1.1), shake]}>
      <mesh geometry={frame} position={[0, 0, -0.1]}><WarmGold glow={0.05} /></mesh>
      <mesh geometry={body} position={[0, 0, -0.08]}><meshPhysicalMaterial color="#0C0D14" roughness={0.15} clearcoat={1} clearcoatRoughness={0.05} envMapIntensity={1} /></mesh>
      <mesh geometry={screen} position={[0, 0, 0.125]}><meshBasicMaterial map={tex} toneMapped={false} /></mesh>
      <mesh position={[0, 1.02, 0.13]}><capsuleGeometry args={[0.035, 0.22, 4, 12]} /><meshBasicMaterial color="#05060B" /></mesh>
      <mesh geometry={ring} position={[0, -0.75, 0.14]} scale={1 + pulse * 1.1}><Glow c="#5CE07E" opacity={0.85 * (1 - pulse)} /></mesh>
      {[0, 1, 2].map((i) => { const on = Math.max(0, Math.sin(t * 4 - i * 0.9));
        return <mesh key={i} geometry={arc} position={[0.48, 1.08, 0.12]} scale={0.3 + i * 0.2}><meshStandardMaterial color="#FFC65A" emissive="#FFB020" emissiveIntensity={0.3 + 0.7 * on} roughness={0.4} /></mesh>; })}
    </group>
  );
};

export const MODELS: Record<string, ModelDef> = {
  bolt: {C: Bolt},
  trophy: {C: Trophy},
  gear: {C: Gear},
  bulb: {C: Bulb},
  leaf: {C: Leaf},
  sprout: {C: Sprout},
  robot: {C: Robot},
  chip: {C: Chip},
  cap: {C: Cap, tilt: 0.42},
  book: {C: Book},
  target: {C: Target},
  shield: {C: Shield},
  medal: {C: Medal},
  magnifier: {C: Magnifier},
  question: {C: Question},
  chartUp: {C: ChartUp, tilt: 0.12},
  chartDown: {C: ChartDown, tilt: 0.12},
  rocket: {C: Rocket},
  hourglass: {C: Hourglass, tilt: 0.12},
  globe: {C: Globe},
  stairs: {C: Stairs, tilt: 0.12},
  team: {C: Team, tilt: 0.1},
  mentor: {C: Mentor, tilt: 0.1},
  tiles: {C: Tiles},
  star: {C: Star},
  clock: {C: Clock},
  coins: {C: Coins, tilt: 0.3},
  clipboard: {C: Clipboard},
  heart: {C: Heart},
  gift: {C: Gift, tilt: 0.1},
  xmasTree: {C: XmasTree},
  phone: {C: Phone},
};

export const FALLBACK_MODEL = 'star';
