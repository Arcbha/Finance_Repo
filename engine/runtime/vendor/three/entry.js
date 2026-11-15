// three.js r180 (MIT) + the addons a reel may use — loaded by libs.js when shotlist.libs has "three".
// Post-processing is three's own EffectComposer (the vanilla engine has no React, so react-postprocessing's passes
// come from here). Frame-history passes (AfterimagePass) are left out on purpose: a frame must not depend on the last one.
import * as THREE from 'three';
import { EffectComposer } from './addons/postprocessing/EffectComposer.js';
import { RenderPass } from './addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from './addons/postprocessing/UnrealBloomPass.js';
import { BokehPass } from './addons/postprocessing/BokehPass.js';
import { FilmPass } from './addons/postprocessing/FilmPass.js';
import { OutputPass } from './addons/postprocessing/OutputPass.js';
import { ShaderPass } from './addons/postprocessing/ShaderPass.js';
import { RenderPixelatedPass } from './addons/postprocessing/RenderPixelatedPass.js';
import { RGBShiftShader } from './addons/shaders/RGBShiftShader.js';
import { VignetteShader } from './addons/shaders/VignetteShader.js';
import { RoundedBoxGeometry } from './addons/geometries/RoundedBoxGeometry.js';
import { TextGeometry } from './addons/geometries/TextGeometry.js';
import { FontLoader } from './addons/loaders/FontLoader.js';
import { GLTFLoader } from './addons/loaders/GLTFLoader.js';
import { SVGLoader } from './addons/loaders/SVGLoader.js';
import { RoomEnvironment } from './addons/environments/RoomEnvironment.js';
import * as BufferGeometryUtils from './addons/utils/BufferGeometryUtils.js';
import { Line2 } from './addons/lines/Line2.js';
import { LineMaterial } from './addons/lines/LineMaterial.js';
import { LineGeometry } from './addons/lines/LineGeometry.js';

export default {
  THREE,
  X: { EffectComposer, RenderPass, UnrealBloomPass, BokehPass, FilmPass, OutputPass, ShaderPass, RenderPixelatedPass, RGBShiftShader,
    VignetteShader, RoundedBoxGeometry, TextGeometry, FontLoader, GLTFLoader, SVGLoader, RoomEnvironment, BufferGeometryUtils,
    Line2, LineMaterial, LineGeometry },
};
