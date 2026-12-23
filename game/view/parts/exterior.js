// Materials of the outside of the car: Ecotronic Gray Pearl, gloss. kit: the drawing helpers of ../cabin.js.
// Returns materials (by the names used in car.glb, all x_...) and hand(uk): the car itself is never mirrored, only node 'wipers' (wiper arms and mirror housings) changes sides (see web/src/car/REPORT.md).
// Each corner carries red = how open its surroundings are, green = the share of the material's own colour.
import {TYRE, tyreState} from '../tyre.js';
export default kit => {
  const {T, lin} = kit;
  const DECL = 'varying vec3 xw_;\n', HASH = `
    vec3 h3_( vec3 p ) { uvec3 q = uvec3( ivec3( p ) ) * uvec3( 1597334673u, 3812015801u, 2798796415u ); uint n = ( q.x ^ q.y ^ q.z ); q = n * uvec3( 1597334673u, 3812015801u, 2798796415u ); return vec3( q ^ ( q >> 15u ) ) * ( 1. / 4294967295. ); }\n`;
  // open air: no light stored for the inside of the car, only the shade of the car's own parts
  function out(m, {normal = '', colour = '', key = '', rough = '', tyre = false} = {}) {
    m.vertexColors = true; const solid = m.side === T.FrontSide; if (solid) m.side = T.DoubleSide;
    m.onBeforeCompile = s => {
      if (tyre) for (const k of ['turn_', 'fast_', 'side_', 'tread_']) s.uniforms[k] = tyreState[k];
      s.vertexShader = DECL + (tyre ? 'varying vec2 ty_;\n' : '') + s.vertexShader.replace('#include <fog_vertex>', `#include <fog_vertex>\n  xw_ = ( modelMatrix * vec4( transformed, 1. ) ).xyz;${tyre ? ' ty_ = uv;' : ''}`);
      s.fragmentShader = DECL + 'float occ_ = 1.;\n' + (tyre ? TYRE.decl : '') + HASH + s.fragmentShader.replace('#include <color_fragment>', `diffuseColor.rgb *= vColor.g;\n${colour}`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + rough)
        .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + normal)
        .replace('#include <opaque_fragment>', solid ? 'if ( ! gl_FrontFacing ) outgoingLight = vec3( .0035, .0036, .0039 ) * ( .3 + vColor.r );\n#include <opaque_fragment>' : '#include <opaque_fragment>')
        .replace('#include <aomap_fragment>', `{
          float o_ = clamp( vColor.r, 0., 1. ) * occ_, g_ = o_ * o_ * ( 3. - 2. * o_ );
          reflectedLight.indirectDiffuse *= o_; reflectedLight.indirectSpecular *= mix( g_, 1., .15 ); reflectedLight.directDiffuse *= mix( o_, 1., .5 ); reflectedLight.directSpecular *= mix( o_, 1., .5 );
          #ifdef USE_CLEARCOAT
          clearcoatSpecularIndirect *= mix( g_, 1., .25 );
          #endif
          ${tyre ? 'reflectedLight.indirectDiffuse *= 2.6; reflectedLight.indirectSpecular *= 1.5;' : ''}
        }`);
    };
    m.customProgramCacheKey = () => 'x_' + key + (solid ? 'd' : ''); return m;
  }
  const std = (o, x) => out(new T.MeshStandardMaterial(o), x), phy = (o, x) => out(new T.MeshPhysicalMaterial(o), x);
  // Pearl: aluminium flakes and a little blue-green mica under a clear coat. Flakes of .5 mm, each tilted its own way; they blend into an even sheen as soon as they are smaller than a pixel.
  const flake = `{
    vec3 p_ = xw_ * 2000.; float w_ = max( length( dFdx( p_ ) ), length( dFdy( p_ ) ) ), a_ = 1. - smoothstep( .35, 1.6, w_ );
    if ( a_ > 0. ) { vec3 r_ = h3_( floor( p_ ) ) * 2. - 1.; normal = normalize( normal + a_ * .16 * r_ * abs( r_ ) ); }
  }`;
  const pearl = `{ float f_ = 1. - abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ); diffuseColor.rgb *= mix( vec3( 1.03, 1., .985 ), vec3( .74, .84, .90 ), smoothstep( .15, .95, f_ ) ); }`;
  const paint = phy({color: lin(.113, .138, .159), metalness: .80, roughness: .50, clearcoat: 1, clearcoatRoughness: .015}, {normal: flake, colour: pearl, key: 'paint'});
  // moulded plastic: a fine grain that only shows close up
  const grain = a => `{ vec3 p_ = xw_ * 900.; float w_ = max( length( dFdx( p_ ) ), length( dFdy( p_ ) ) ), a_ = 1. - smoothstep( .3, 1.2, w_ ); if ( a_ > 0. ) normal = normalize( normal + a_ * ${a.toFixed(2)} * ( h3_( floor( p_ ) ) * 2. - 1. ) ); }`;
  const black = (v, r, o = {}, x = {}) => phy({color: lin(v, v * 1.02, v * 1.08), roughness: r, specularIntensity: .6, ...o}, {...x, key: (x.key || '') + 'k'});
  // Glass: a tint over what lies behind it, plus the full reflection (three.js would fade that with the tint). From inside the reflection is left out: there it is the dark cabin.
  const glass = (o, c, wires) => {
    const m = new T.MeshPhysicalMaterial({color: 0, roughness: .02, transparent: true, opacity: o, depthWrite: false, side: T.DoubleSide, premultipliedAlpha: true});
    m.onBeforeCompile = s => {
      s.uniforms.tint_ = {value: new T.Color(c)};
      if (wires) s.vertexShader = DECL + s.vertexShader.replace('#include <fog_vertex>', '#include <fog_vertex>\n  xw_ = ( modelMatrix * vec4( transformed, 1. ) ).xyz;');
      s.fragmentShader = (wires ? DECL : '') + 'uniform vec3 tint_;\n' + s.fragmentShader.replace('#include <opaque_fragment>', `
        vec3 r_ = gl_FrontFacing ? min( reflectedLight.directSpecular + reflectedLight.indirectSpecular, vec3( 24. ) ) : vec3( 0. ); float f_ = pow( 1. - abs( dot( normalize( vViewPosition ), normal ) ), 5. );
        float w_ = 0.;
        ${wires || ''}
        gl_FragColor = vec4( r_ + tint_ * opacity, clamp( max( opacity, w_ ) + ( 1. - opacity ) * ( .04 + .8 * f_ ), 0., 1. ) );`).replace('#include <premultiplied_alpha_fragment>', '');
    };
    m.customProgramCacheKey = () => 'x_glass' + (wires ? 'w' : ''); return m;
  };
  // heating wires of the rear window: a dark line every 27 mm, .9 mm wide, spread over the pixel when that is wider
  const WIRES = 'float y_ = ( xw_.y - .815 ) / .027, d_ = fwidth( y_ ), h_ = max( d_, .034 ); w_ = .97 * min( 1., .034 / h_ ) * ( 1. - smoothstep( .5 * h_, .5 * h_ + d_, abs( y_ - floor( y_ + .5 ) ) ) ) * step( - .5, y_ ) * step( y_, 7.5 );';
  // the road under the car: the sky it hides, and the shadow of the sun
  const shade = new T.MeshStandardMaterial({color: 0, roughness: 1, vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4});
  shade.onBeforeCompile = s => {
    s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', '').replace('#include <shadowmap_pars_fragment>', `#include <shadowmap_pars_fragment>
      float sunMask_() { float m_ = 1.;      // only lamps that are switched on
        #if NUM_DIR_LIGHT_SHADOWS > 0
        DirectionalLightShadow l_;
        #pragma unroll_loop_start
        for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) { l_ = directionalLightShadows[ i ]; if ( dot( directionalLights[ i ].color, vec3( 1. ) ) > .001 ) m_ *= getShadow( directionalShadowMap[ i ], l_.shadowMapSize, l_.shadowIntensity, l_.shadowBias, l_.shadowRadius, vDirectionalShadowCoord[ i ] ); }
        #pragma unroll_loop_end
        #endif
        return m_; }`)
      .replace('#include <opaque_fragment>', 'float sky_ = vColor.r, sun_ = sunMask_(); gl_FragColor = vec4( 0., 0., 0., 1. - ( .30 * sky_ + .70 * sun_ * mix( smoothstep( 0., .7, sky_ ), 1., .4 ) ) );');
  };
  shade.customProgramCacheKey = () => 'x_shade';
  const materials = {
    x_paint: paint,
    x_gloss: std({color: lin(.0045, .0046, .005), roughness: .045}, {key: ''}),
    x_black: black(.0105, .60, {}, {normal: grain(.10), key: 'b'}),
    x_satin: std({color: lin(.155, .158, .165), metalness: .95, roughness: .40}, {normal: flake.replace('.16', '.10'), key: 's'}),
    x_accent: phy({color: lin(.72, .062, .014), roughness: .34, clearcoat: .7, clearcoatRoughness: .08}, {key: 'g'}),
    x_red: phy({color: lin(.46, .008, .008), roughness: .3, clearcoat: .8, clearcoatRoughness: .05}, {key: 'g'}),
    x_silver: std({color: lin(.52, .535, .56), metalness: .92, roughness: .30}, {key: ''}),
    x_ink: std({color: lin(.115, .118, .125), metalness: .95, roughness: .20}, {key: ''}),
    x_rubber: black(.0095, .78, {}, {key: ''}), x_frit: black(.0045, .30, {}, {key: ''}),
    x_white: std({color: lin(.78, .79, .80), roughness: .38}, {key: ''}),
    // number plates: blank faces, uv 0..1 across each (u from the left as read, v from the bottom)
    x_plate_f: std({color: lin(.78, .79, .80), roughness: .38}, {key: ''}), x_plate_r: std({color: lin(.78, .79, .80), roughness: .38}, {key: ''}),
    x_mirror: std({color: lin(.72, .75, .78), metalness: 1, roughness: .03}, {key: ''}),
    x_disc: std({color: lin(.30, .30, .31), metalness: .95, roughness: .32}, {key: ''}),
    x_void: std({color: lin(.004, .004, .0045), roughness: .7, side: T.DoubleSide}, {key: 'v'}),   // whatever lies behind gaps, lamps and grilles
    // lamps
    x_drl: std({color: lin(.6, .6, .6), roughness: .4, emissive: lin(1, 1.02, 1.08), emissiveIntensity: 5.5}, {key: ''}),
    x_tail: std({color: lin(.3, .01, .006), roughness: .35, emissive: lin(1, .010, .003), emissiveIntensity: .8}, {key: ''}),
    x_tail_off: phy({color: lin(.16, .006, .006), roughness: .25, clearcoat: 1, clearcoatRoughness: .04}, {key: 'g'}),
    x_pixel: std({color: lin(.36, .37, .385), metalness: .85, roughness: .3}, {key: ''}), x_lampgrid: std({color: lin(.30, .33, .38), metalness: .9, roughness: .26}, {key: ''}),
    x_projector: phy({color: lin(.03, .035, .045), roughness: .06, clearcoat: 1, clearcoatRoughness: .01}, {key: 'g'}), x_ind: std({color: lin(.62, .60, .55), roughness: .25}, {key: ''}),
    x_lens: glass(.05, 0x000000), x_shade: shade,
    // glazing: privacy glass behind the front seats, lightly tinted elsewhere
    x_glass_f: glass(.10, 0x040806), x_glass_s: glass(.14, 0x040806), x_glass_r: glass(.80, 0x030303), x_glass_d: glass(.80, 0x030303, WIRES),
    // wheels
    x_cut: std({color: lin(.88, .885, .90), metalness: .78, roughness: .30}, {key: ''}), x_rim: std({color: lin(.040, .042, .046), metalness: .35, roughness: .40}, {key: ''}), x_tyre: black(.02, .8, {specularIntensity: .42}, {tyre: true, colour: TYRE.colour, rough: TYRE.rough, normal: TYRE.normal, key: 'ty'}),
  };
  for (const k in materials) { materials[k].name = k; materials[k].shadowSide = T.DoubleSide; materials[k].userData.noShadow = /glass|lens|shade/.test(k); }   // noShadow: these do not cast
  return {materials, hand() {}};
};
