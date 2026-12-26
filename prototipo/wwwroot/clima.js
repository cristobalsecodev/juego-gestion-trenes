// El tiempo que hace. No cambia las reglas del juego, solo lo que se ve y se oye.
// No sabe de modelos: es un añadido al material de todos, con tres medidas (mojado, nieve y polvo) que suben y bajan
// despacio, y unas partículas alrededor de la cámara. En Unity se haría igual: un sombreador común y un sistema global.
import { conSuelo } from './suelo.js';

/** cielo: de arriba al horizonte y al suelo. sol: fuerza. niebla: color y de dónde a dónde. */
export const TIEMPOS = {
  despejado: { nombre: 'Despejado', cielo: ['#4f8fc9', '#8bb9dd', '#d5e3e8', '#e6e6da'], sol: 3.1, luz: .75, niebla: ['#d9e2e0', 500, 1900] },
  lluvia: { nombre: 'Lluvia', cielo: ['#59636b', '#78838a', '#99a2a6', '#a3aaab'], sol: .55, luz: .8, niebla: ['#99a2a6', 90, 900], mojado: 1 },
  nieve: { nombre: 'Nieve', cielo: ['#8f9aa3', '#aab4bb', '#ccd3d7', '#d8dddf'], sol: .9, luz: .95, niebla: ['#ccd3d7', 60, 620], nieve: 1 },
  arena: { nombre: 'Tormenta de arena', cielo: ['#a87a45', '#bd8f56', '#cda36a', '#cda36a'], sol: 1.1, luz: .7, niebla: ['#c79c63', 12, 260], polvo: 1 },
};
const SUBE = { mojado: 9, nieve: 45, polvo: 40 }, BAJA = { mojado: 40, nieve: 30, polvo: 25 };     // segundos de nada a todo, y al revés

export function crearClima(T, escena, sol, r, { tactil, cielo, lienzoCielo, ensuciar }) {
  const u = { mojado: { value: 0 }, nieve: { value: 0 }, polvo: { value: 0 }, hora: { value: 0 } };
  let tipo = null, meta = TIEMPOS.despejado, luna = null, dentro = false;

  // ---- lo que le pasa a cada superficie. La nieve y el polvo se posan en lo que mira hacia arriba
  const RUIDO = `float cAzar(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float cRuido(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(cAzar(i),cAzar(i+vec2(1,0)),f.x),mix(cAzar(i+vec2(0,1)),cAzar(i+vec2(1,1)),f.x),f.y);}`;
  function vestir(m, suelo = 0) {
    if (!m.isMeshStandardMaterial || m.userData.clima || m.transparent) return m; m.userData.clima = true; const limpio = /carril|rail/i.test(m.name);     // los carriles los limpian las ruedas
    m.onBeforeCompile = s => {
      Object.assign(conSuelo(s).uniforms, { cMojado: u.mojado, cNieve: u.nieve, cPolvo: u.polvo });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 cSitio;varying float cArriba;').replace('#include <project_vertex>', `#include <project_vertex>
        { vec4 q=vec4(transformed,1.);vec3 n=objectNormal;
        #ifdef USE_INSTANCING
          q=instanceMatrix*q;n=mat3(instanceMatrix)*n;
        #endif
        cSitio=(modelMatrix*q).xyz;cArriba=normalize(mat3(modelMatrix)*n).y; }`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 cSitio;varying float cArriba;uniform float cMojado,cNieve,cPolvo;float cCapa=0.,cCharco=0.;\n${RUIDO}`)
        .replace('#include <color_fragment>', `#include <color_fragment>
        { float a=gl_FrontFacing?cArriba:-cArriba;
        #ifdef FLIP_SIDED
          a=-a;
        #endif
          float g=cRuido(cSitio.xz*1.7)*.6+cRuido(cSitio.xz*7.3+cSitio.y)*.4;
          float n=smoothstep(1.02-cNieve*.72,1.2-cNieve*.72,smoothstep(.3,.85,a)*.8+g*.42)*step(.01,cNieve)${limpio ? '*.12' : ''};
          float p=cPolvo*(.22+.6*smoothstep(-.1,.9,a))*(.65+.5*g);
          ${suelo ? 'cCharco=cMojado*smoothstep(.58,.72,cRuido(cSitio.xz*.23)*.7+cRuido(cSitio.xz*.9)*.3);' : ''}
          diffuseColor.rgb*=1.-cMojado*(.34+.25*cCharco);
          diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.56,.37,.18),clamp(p,0.,.85));
          diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.89,.93),n*.96);cCapa=max(n,p); }`)
        .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        roughnessFactor=mix(roughnessFactor*(1.-cMojado*.5),.06,cCharco);roughnessFactor=mix(roughnessFactor,.95,cCapa);`)
        .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor*=1.-cCapa;');
    };
    m.customProgramCacheKey = () => 'clima' + suelo + limpio; m.needsUpdate = true; return m;
  }

  // ---- lo que cae: una caja de partículas que va con la cámara. Cada una vuelve a entrar por el otro lado
  function particulas(cuantas, caja, vel, { raya = 0, tam = 0, color, opaco, revuelo = 0 }) {
    const g = new T.BufferGeometry(), n = raya ? 2 : 1, p = new Float32Array(cuantas * 3 * n), e = new Float32Array(cuantas * n);
    for (let i = 0; i < cuantas; i++) { const q = [Math.random(), Math.random(), Math.random()]; for (let k = 0; k < n; k++) { p.set(q, (i * n + k) * 3); e[i * n + k] = k } }
    g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('extremo', new T.BufferAttribute(e, 1));
    const m = new T.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: { hora: u.hora, ojo: { value: new T.Vector3() }, caja: { value: new T.Vector3(...caja) }, vel: { value: new T.Vector3(...vel) }, raya: { value: raya }, tam: { value: tam }, color: { value: new T.Color(color) }, opaco: { value: 0 }, revuelo: { value: revuelo }, hueco: { value: 0 }, alto: { value: 800 }, piso: { value: 0 } },
      vertexShader: `attribute float extremo;uniform vec3 ojo,caja,vel;uniform float hora,raya,tam,revuelo,hueco,alto,piso;varying float vA;
        void main(){vec3 b=position*caja,q=b+vel*hora*(.8+.4*position.x);q+=revuelo*vec3(sin(hora*1.3+position.y*40.),sin(hora*1.7+position.x*33.)*.4,cos(hora*1.1+position.z*37.));
        q=mod(q-ojo,caja)-caja*.5;float d=length(q);vA=smoothstep(.5,.36,max(max(abs(q.x)/caja.x,abs(q.y)/caja.y),abs(q.z)/caja.z))*smoothstep(hueco,hueco+.6,d)*step(piso-.7,ojo.y+q.y);
        q+=ojo-normalize(vel)*raya*extremo;vec4 v=viewMatrix*vec4(q,1.);gl_Position=projectionMatrix*v;gl_PointSize=clamp(tam*alto/max(.3,-v.z),1.,26.);}`,
      fragmentShader: `uniform vec3 color;uniform float opaco;varying float vA;void main(){float a=1.;${raya ? '' : 'a=smoothstep(.5,.12,length(gl_PointCoord-.5));'}gl_FragColor=vec4(color,a*opaco*vA);
        #include <colorspace_fragment>
        }`,
    });
    const o = raya ? new T.LineSegments(g, m) : new T.Points(g, m); o.frustumCulled = false; o.visible = false; o.renderOrder = 5; escena.add(o); o.userData = { opaco }; return o;
  }
  const k = tactil ? .45 : 1, cae = {
    lluvia: [particulas(9000 * k | 0, [46, 26, 46], [1.5, -17, .6], { raya: .55, color: '#c3d0d8', opaco: .42 })],
    nieve: [particulas(9000 * k | 0, [52, 28, 52], [.9, -1.7, .4], { tam: .055, color: '#ffffff', opaco: .95, revuelo: .5 })],
    arena: [particulas(6000 * k | 0, [44, 16, 44], [17, -.7, 3], { raya: .5, color: '#e6c48f', opaco: .34, revuelo: .4 }), particulas(500 * k | 0, [60, 14, 60], [12, -.2, 2], { tam: 3.2, color: '#cfa268', opaco: .1, revuelo: 1.2 })],
  };

  // ---- el agua, la nieve y el polvo en la luna de la cabina. Su UV va en metros
  const mLuna = new T.ShaderMaterial({
    transparent: true, depthWrite: false, side: T.DoubleSide,
    ...conSuelo({ uniforms: { hora: u.hora, agua: { value: 0 }, copos: { value: 0 }, polvo: { value: 0 } }, vertexShader: '#include <common>\nvarying vec2 vUv;void main(){vUv=uv;vec3 transformed=position;\n#include <project_vertex>\n}' }),
    fragmentShader: `varying vec2 vUv;uniform float hora,agua,copos,polvo;${RUIDO}
      float gotas(vec2 p,float n,float cae){p.y+=cae*hora;vec2 q=p*n,i=floor(q),f=fract(q)-.5;float z=cAzar(i),t=fract(z*7.+hora*(.25+z*.3));vec2 c=(vec2(cAzar(i+3.),cAzar(i+7.))-.5)*.5;
        float d=length((f-c)*vec2(1.,.8)),R=.05+.2*z*z;return smoothstep(R,R*.55,d)*step(.35,z)*smoothstep(0.,.08,t)*smoothstep(1.,.6,t);}
      void main(){float g=max(gotas(vUv,17.,.0),max(gotas(vUv+3.1,29.,.0),gotas(vUv+7.7,9.,.05)))*agua,c=gotas(vUv+1.3,24.,.0)*copos;
        float p=polvo*(.12+.3*cRuido(vUv*6.)*cRuido(vUv*31.));vec3 k=mix(vec3(.8,.86,.9),vec3(1.),step(.01,copos));gl_FragColor=vec4(mix(k,vec3(.72,.53,.32),step(max(g,c),p)),max(max(g*.42,c*.85),p));
        #include <colorspace_fragment>
      }`,
  });
  function enCabina(malla) { dentro = !!malla; if (luna === malla) return; if (luna) luna.material = luna.userData.suyo; luna = malla; if (malla) { malla.userData.suyo ??= malla.material; malla.material = mLuna } }

  // ---- cielo y luz
  const pmrem = new T.PMREMGenerator(r); let entorno = null; const A = new T.Color(), B = new T.Color();
  function pintarCielo(t) {
    const c = lienzoCielo.getContext('2d'), g = c.createLinearGradient(0, 0, 0, 256), n = t.cielo; for (const [p, q] of [[0, n[0]], [.3, n[1]], [.47, n[2]], [.5, n[3]], [.53, t.nieve ? '#c9cfd2' : t.polvo ? '#b08a57' : '#8b8f6e'], [1, t.nieve ? '#aeb4b8' : '#6e6a55']]) g.addColorStop(p, q);
    c.fillStyle = g; c.fillRect(0, 0, 16, 256); cielo.needsUpdate = true; const v = entorno; entorno = pmrem.fromEquirectangular(cielo); escena.environment = entorno.texture; v?.dispose();
  }
  /** Cambia el tiempo. «ya» es sin esperar a que se moje o se cubra. */
  function poner(cual, ya) {
    if (cual === tipo) return; tipo = TIEMPOS[cual] ? cual : 'despejado'; meta = TIEMPOS[tipo]; pintarCielo(meta); sol.intensity = meta.sol; escena.environmentIntensity = meta.luz; escena.fog.color.set(meta.niebla[0]); escena.fog.near = meta.niebla[1]; escena.fog.far = meta.niebla[2];
    if (ya) for (const q of ['mojado', 'nieve', 'polvo']) u[q].value = meta[q] ?? 0; ensuciar();
  }
  let techo = false, sombra = 0;
  /** Dentro de un túnel no llueve ni entra el sol. */
  const bajoTecho = si => techo = si;
  /** Hace pasar el tiempo. «piso» es la altura del suelo bajo la cámara. Devuelve si hay que volver a pintar. */
  function pasar(dt, camara, fija, piso = 0) {
    let cambia = false; u.hora.value += dt;
    if (sombra !== +techo) { sombra = techo ? Math.min(1, sombra + dt * 2.5) : Math.max(0, sombra - dt * 2.5); sol.intensity = meta.sol * (1 - .75 * sombra); escena.environmentIntensity = meta.luz * (1 - .6 * sombra); cambia = true }
    for (const q of ['mojado', 'nieve', 'polvo']) { const m = meta[q] ?? 0, v = u[q].value; if (v !== m) { u[q].value = m > v ? Math.min(m, v + dt / SUBE[q]) : Math.max(m, v - dt / BAJA[q]); cambia = true } }
    for (const n in cae) for (const o of cae[n]) {
      const d = o.material.uniforms, m = n === tipo ? o.userData.opaco : 0; if (d.opaco.value !== m) d.opaco.value += Math.max(-dt * .5, Math.min(dt * .5, m - d.opaco.value)); o.visible = d.opaco.value > .001 && !techo; if (!o.visible) continue; cambia = true;
      // Lejos, la caja se pone delante de la cámara para que siga viéndose caer. Dentro de una cabina no llueve.
      d.ojo.value.copy(camara.position); if (!fija) { camara.getWorldDirection(DIR); d.ojo.value.addScaledVector(DIR, 14) } d.hueco.value = dentro ? 3.2 : fija ? .3 : 0; d.alto.value = r.domElement.height; d.piso.value = piso;
    }
    mLuna.uniforms.agua.value = tipo === 'lluvia' ? 1 : 0; mLuna.uniforms.copos.value = tipo === 'nieve' ? 1 : 0; mLuna.uniforms.polvo.value = u.polvo.value;
    return cambia;
  }
  const DIR = new T.Vector3(); poner('despejado', true);
  return { vestir, poner, pasar, enCabina, bajoTecho, get tipo() { return tipo }, get limpia() { return tipo === 'lluvia' || tipo === 'nieve' } };
}
