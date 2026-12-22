import * as T from './vendor/three.min.js';import {track} from './looks.js';
export const SUN=new T.Vector3(.85,.62,.5).normalize();export function lightEnv(){const s=new T.Scene();s.add(track(true));return s}
export async function loadCircuit(){const g=track(),sky=g.children[0];g.position.y=.34;const G=new T.Group();G.add(...g.children.slice(1));G.position.y=.34;const R=80;return{group:G,sky,length:2100,startS:14,corners:[{name:'Test',s:600}],credit:'',pose:s=>({position:new T.Vector3(0,0,s),quaternion:new T.Quaternion()}),speedAt:()=>30,curvatureAt:s=>.02*Math.sin(s/60)}}
