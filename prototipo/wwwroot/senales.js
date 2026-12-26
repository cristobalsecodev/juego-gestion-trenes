// Las luces de las señales. El modelo trae los focos apagados: encima del que toca se pone un disco encendido y, a su alrededor, un resplandor
// que de lejos no se hace más pequeño que unos puntos de la pantalla. Solo se ven por delante, como las de verdad.
import { alto as delSuelo } from './suelo.js';

// Lo que enseña cada una, en el orden de Aspecto en Senales.cs: el foco que se enciende en una baja y en una alta.
const FOCOS = [['rojo', 'rojo'], ['blanco', 'verde'], ['blanco', 'amarillo']], LUZ = { rojo: '#ff2a1a', verde: '#2dff7a', amarillo: '#ffb21e', blanco: '#f4f8ff' };
/** El color con el que se pinta en el plano. */
export const colorDe = (aspecto, alta) => ({ rojo: '#e02a1f', verde: '#27b04f', amarillo: '#ffc61a', blanco: '#ffffff' })[FOCOS[aspecto][+alta]];

export function crearLuces(T, grupo) {
  let suyas = [], vistas = '', discos = null, halos = null;
  const redondo = new T.CircleGeometry(.079, 20), encendido = new T.MeshBasicMaterial({ toneMapped: false, side: T.DoubleSide }), C = new T.Color(), M = new T.Matrix4();
  const halo = new T.ShaderMaterial({
    transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { alto: { value: 800 }, nitidez: { value: 1 } },
    vertexShader: `attribute vec3 color,mira;uniform float alto,nitidez;varying vec3 vC;void main(){vC=color*smoothstep(.02,.4,dot(normalize(cameraPosition-position),mira));
      vec4 v=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;gl_PointSize=clamp(.95*alto/max(.3,-v.z),7.*nitidez,90.*nitidez);if(max(vC.r,max(vC.g,vC.b))<.01)gl_Position=vec4(2.,2.,2.,1.);}`,
    fragmentShader: `varying vec3 vC;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vC*(smoothstep(.34,.12,d)+.5*pow(max(0.,1.-d),2.)),1.);
      #include <colorspace_fragment>
      }`,
  });
  function quitar() { for (const o of [discos, halos]) if (o) grupo.remove(o); discos?.dispose(); halos?.geometry.dispose(); discos = halos = null }
  return {
    /** Cambian las señales: la matriz de cada una y su modelo ya cargado. */
    poner(lista) {
      quitar(); suyas = lista; vistas = ''; const n = lista.length; if (!n) return;
      for (const { m } of lista) m.focos ??= Object.fromEntries(Object.keys(LUZ).map(k => [k, m.niveles.find(e => e)?.getObjectByName('Foco_' + k)]).filter(q => q[1]).map(([k, o]) => { const c = new T.Box3().setFromObject(o), p = c.getCenter(new T.Vector3()); p.z = c.min.z - .006; return [k, p] }));
      discos = new T.InstancedMesh(redondo, encendido, n); discos.frustumCulled = false; halos = new T.Points(new T.BufferGeometry(), halo); halos.frustumCulled = false; halos.renderOrder = 4;
      for (const k of ['position', 'color', 'mira']) halos.geometry.setAttribute(k, new T.BufferAttribute(new Float32Array(n * 3), 3)); grupo.add(discos, halos);
    },
    /** Enciende en cada una el foco que toca. Verdadero si ha cambiado algo. */
    ver(aspectos) {
      const k = aspectos.join(''); if (!discos || k === vistas || aspectos.length !== suyas.length) return false; vistas = k; const { position: p, color: c, mira: d } = halos.geometry.attributes, v = new T.Vector3();
      suyas.forEach(({ m, mt }, i) => {
        const foco = FOCOS[aspectos[i]][+/Alta/.test(m.nombre)], q = m.focos[foco]; C.set(LUZ[foco]); discos.setMatrixAt(i, M.makeTranslation(q.x, q.y, q.z).premultiply(mt)); discos.setColorAt(i, C);
        v.copy(q).applyMatrix4(mt); p.setXYZ(i, v.x, v.y + delSuelo(v.x, v.z), v.z); c.setXYZ(i, C.r, C.g, C.b); v.set(0, 0, -1).transformDirection(mt); d.setXYZ(i, v.x, v.y, v.z);
      });
      discos.instanceMatrix.needsUpdate = discos.instanceColor.needsUpdate = p.needsUpdate = c.needsUpdate = d.needsUpdate = true; return true;
    },
    medir(alto, nitidez, fov) { halo.uniforms.alto.value = alto * nitidez / (2 * Math.tan(fov * Math.PI / 360)); halo.uniforms.nitidez.value = nitidez },
  };
}
