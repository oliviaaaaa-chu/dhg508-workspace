import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const MODEL_URL = "/artifacts/tripo-figure.glb";
const TOTAL_H = 2.62;

const THEORIES = {
  ivory: {
    title: "象牙 · An ivory tusk",
    body: "Museum director Lei Yu (雷雨) favours this: the two hand-rings are not aligned on one axis, so nothing straight could pass through both — but a curved tusk could. Pit No. 2 held some 60 elephant tusks, many laid right on top of the bronzes.",
    note: "Caveat: no image or text from antiquity shows the figure holding a tusk. Unproven, but the geometry fits.",
    who: "四川省文物局 2022; 雷雨 (Sanxingdui Museum)",
  },
  zhang: {
    title: "玉璋 · A jade zhang",
    body: "A ceremonial blade of ancient Shu. Jade zhang were excavated at Sanxingdui itself — one, the jade bi-zhang with incised ritual scenes, is on the same prohibited-exhibition list as the figure.",
    note: "The zhang could rest in one ring alone: the two hands need not share one object.",
    who: "人民网四川频道 2021; 文物有声 2023",
  },
  cong: {
    title: "玉琮 · A jade cong",
    body: "A cong is square outside, round inside — matching hands that grip a round hole from a square body. Some scholars proposed the figure held one cong in each hand.",
    note: "Wan Jiao (万娇) doubts it: in the excavation line-drawings the thumbs narrow, too slim for a cong.",
    who: "人民网四川频道 2021; 万娇 (四川省文物考古研究院)",
  },
  sceptre: {
    title: "金杖 · A gold sceptre",
    body: "A 143 cm gold sceptre was found in Pit No. 1 — emblem of political and religious power. An appealing match for a priest-king.",
    note: "Sun Hua (孙华) rejects it: the two ring-holes are angled off-axis and their bore is far wider than the sceptre's 2.3 cm cross-section.",
    who: "人民网四川频道 2021; 孙华 (北京大学)",
  },
  nothing: {
    title: "空手 · Nothing at all",
    body: "The hands may be exaggerated ritual gesture, not a grip. Figures on the base of bronze tree No. 2 and the beast-crowned figure hold the same raised-and-lowered pose, likewise empty.",
    note: "Sun Hua: the pose may itself be the message — a ritual language, spoken without objects.",
    who: "人民网四川频道 2021; 孙华 (北京大学)",
  },
};

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x101314);
scene.fog = new THREE.Fog(0x101314, 8, 18);

const camera = new THREE.PerspectiveCamera(42, innerWidth / innerHeight, 0.1, 100);
camera.position.set(4.6, 2.1, 4.6);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
document.getElementById("stage").appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1.35, 0);
controls.enableDamping = true;
controls.minDistance = 3;
controls.maxDistance = 10;
controls.maxPolarAngle = Math.PI * 0.52;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.7;
renderer.domElement.addEventListener("pointerdown", () => (controls.autoRotate = false), { once: true });

scene.add(new THREE.AmbientLight(0x334036, 1.1));
const key = new THREE.SpotLight(0xfff2dc, 60, 20, Math.PI / 5, 0.5, 1.6);
key.position.set(3.5, 5.5, 3);
key.target.position.set(0, 1.2, 0);
scene.add(key, key.target);
const rim = new THREE.DirectionalLight(0x9fc4a8, 1.4);
rim.position.set(-4, 3, -3);
scene.add(rim);

const ground = new THREE.Mesh(
  new THREE.CircleGeometry(9, 64),
  new THREE.MeshStandardMaterial({ color: 0x161b17, roughness: 0.95 })
);
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

let figure = null;
const hands = new THREE.Vector3(0, 1.75, 0.28);
const presented = new Set();
let currentItem = null;

new GLTFLoader().load(MODEL_URL, (gltf) => {
  const root = new THREE.Group();
  gltf.scene.traverse((o) => {
    if (o.isMesh) o.castShadow = true;
  });
  root.add(gltf.scene);

  const box = new THREE.Box3().setFromObject(gltf.scene);
  const size = box.getSize(new THREE.Vector3());
  const s = TOTAL_H / Math.max(size.x, size.y, size.z);
  root.scale.setScalar(s);
  box.setFromObject(root);
  root.position.y = -box.min.y;
  root.position.x = -box.getCenter(new THREE.Vector3()).x * s;

  root.rotation.y = Math.PI;
  scene.add(root);
  figure = root;
  document.getElementById("hud").textContent = "present one of the five offerings";
}, undefined, () => {
  document.getElementById("hud").textContent = "3D model could not be loaded — run code/game/server.py and open http://localhost:8000/code/game/";
});

function votive(kind) {
  if (kind === "ivory") {
    const pts = [
      new THREE.Vector3(0, 0, 0), new THREE.Vector3(0.05, 0.5, 0.02),
      new THREE.Vector3(0.06, 1.0, 0.03), new THREE.Vector3(0, 1.45, 0.02),
    ];
    return new THREE.Mesh(
      new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.055, 12, false),
      new THREE.MeshStandardMaterial({ color: 0xe8dcc2, roughness: 0.45 })
    );
  }
  if (kind === "zhang") {
    const blade = new THREE.Mesh(
      new THREE.CylinderGeometry(0.008, 0.09, 1.0, 4),
      new THREE.MeshStandardMaterial({ color: 0x7fa89b, roughness: 0.35 })
    );
    blade.rotation.y = Math.PI / 4;
    const handle = new THREE.Mesh(
      new THREE.CylinderGeometry(0.035, 0.035, 0.5, 16),
      blade.material
    );
    const g = new THREE.Group();
    handle.position.y = -0.7;
    g.add(blade, handle);
    return g;
  }
  if (kind === "cong") {
    const g = new THREE.Group();
    const m = new THREE.MeshStandardMaterial({ color: 0x6f9c8f, roughness: 0.4 });
    const hole = new THREE.MeshStandardMaterial({ color: 0x14110e, roughness: 1 });
    for (let i = 0; i < 2; i++) {
      const box = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.18, 0.34), m);
      box.position.y = i * 0.18;
      const bore = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.38, 24), hole);
      g.add(box, bore);
      break;
    }
    return g;
  }
  if (kind === "sceptre") {
    return new THREE.Mesh(
      new THREE.CylinderGeometry(0.023, 0.023, 1.43, 16),
      new THREE.MeshStandardMaterial({ color: 0xd8a83c, metalness: 0.9, roughness: 0.25 })
    );
  }
  return new THREE.Group();
}

function present(kind) {
  if (!figure || currentItem) return;
  if (currentItem) scene.remove(currentItem);
  const mesh = votive(kind);
  if (kind !== "nothing") scene.add(mesh);

  const start = new THREE.Vector3(1.6, 0.25, 1.6);
  const target = hands.clone();
  if (kind !== "nothing") {
    mesh.position.copy(start);
    currentItem = mesh;
  }

  const t0 = performance.now();
  const D = 900;
  (function fly() {
    const t = Math.min(1, (performance.now() - t0) / D);
    const e = 1 - Math.pow(1 - t, 3);
    if (kind !== "nothing") {
      mesh.position.lerpVectors(start, target, e);
      mesh.rotation.y = (1 - e) * 2.2;
      mesh.rotation.z = (1 - e) * 0.5;
    }
    if (t < 1) requestAnimationFrame(fly);
  })();

  showVerdict(THEORIES[kind]);
  presented.add(kind);
  for (const b of tray.querySelectorAll("button")) {
    if (b.dataset.item === kind) {
      b.disabled = true;
      b.classList.add("presented");
    }
  }
  if (presented.size === 5) {
    hud.textContent = "all five offered — and the truth is still an open question";
    hud.style.color = "#cfe3d3";
  } else {
    hud.textContent = `offering ${presented.size} of 5 presented`;
  }
}

const verdict = document.getElementById("verdict");
function showVerdict(t) {
  verdict.innerHTML = `<h2>${t.title}</h2>${t.body}
    <div class="note">${t.note}</div>
    <div class="who">${t.who}</div>`;
  verdict.style.display = "block";
}

const tray = document.getElementById("tray");
const hud = document.getElementById("hud");
tray.addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (b) present(b.dataset.item);
});
addEventListener("keydown", (e) => {
  const map = { 1: "ivory", 2: "zhang", 3: "cong", 4: "sceptre", 5: "nothing" };
  if (map[e.key]) present(map[e.key]);
});

const about = document.getElementById("about");
document.getElementById("aboutBtn").addEventListener("click", () => {
  about.style.display = about.style.display === "block" ? "none" : "block";
});

addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

renderer.setAnimationLoop(() => {
  controls.update();
  renderer.render(scene, camera);
});
