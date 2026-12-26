import React, { useRef, useMemo, useState, useEffect, useCallback } from 'react';
import { Canvas, useFrame, useLoader } from '@react-three/fiber';
import { OrbitControls, Line } from '@react-three/drei';
import * as THREE from 'three';
import { STABILITY_COLOR } from '../constants';
const NODE_PALETTE = ['#087a58', '#9a5e08', '#8c1622'];
const ARC_PALETTE = ['#066845', '#7a4e08', '#701420'];
const getNodeColor = (stability) => STABILITY_COLOR(stability, NODE_PALETTE);
const getArcColor = (stability) => STABILITY_COLOR(stability, ARC_PALETTE);

// Utility to create a glowing sprite texture for nodes
const createGlowTexture = (hexColor) => {
  const size = 256;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  const center = size / 2;

  // Clear to transparent
  ctx.clearRect(0, 0, size, size);

  // Wide outer halo for smooth luminous falloff
  const outerHalo = ctx.createRadialGradient(center, center, 0, center, center, center);
  outerHalo.addColorStop(0.0, hexColor + 'ee');
  outerHalo.addColorStop(0.06, hexColor + 'cc');
  outerHalo.addColorStop(0.14, hexColor + '99');
  outerHalo.addColorStop(0.25, hexColor + '55');
  outerHalo.addColorStop(0.40, hexColor + '28');
  outerHalo.addColorStop(0.60, hexColor + '10');
  outerHalo.addColorStop(0.80, hexColor + '06');
  outerHalo.addColorStop(1.0, hexColor + '00');
  ctx.fillStyle = outerHalo;
  ctx.beginPath();
  ctx.arc(center, center, center, 0, Math.PI * 2);
  ctx.fill();

  // Mid glow ring — strong emitted-light feel
  const midGlow = ctx.createRadialGradient(center, center, 0, center, center, center * 0.40);
  midGlow.addColorStop(0.0, '#ffffffff');
  midGlow.addColorStop(0.15, '#ffffffdd');
  midGlow.addColorStop(0.35, hexColor + 'ee');
  midGlow.addColorStop(0.65, hexColor + '66');
  midGlow.addColorStop(1.0, hexColor + '00');
  ctx.fillStyle = midGlow;
  ctx.beginPath();
  ctx.arc(center, center, center * 0.40, 0, Math.PI * 2);
  ctx.fill();

  // White-hot core — intense bright center
  const core = ctx.createRadialGradient(center, center, 0, center, center, center * 0.15);
  core.addColorStop(0.0, '#ffffff');
  core.addColorStop(0.3, '#ffffff');
  core.addColorStop(0.55, '#ffffffcc');
  core.addColorStop(0.8, hexColor + 'dd');
  core.addColorStop(1.0, hexColor + '00');
  ctx.fillStyle = core;
  ctx.beginPath();
  ctx.arc(center, center, center * 0.15, 0, Math.PI * 2);
  ctx.fill();

  const texture = new THREE.CanvasTexture(canvas);
  texture.needsUpdate = true;
  return texture;
};

const CountryNode = ({ country, position, stability, onClick, onHover, onHoverEnd, index, nodeOpacity = 1.0, tier = 1 }) => {
  const spriteRef = useRef();
  const color = getNodeColor(stability);
  const texture = useMemo(() => createGlowTexture(color), [color]);

  useFrame(({ clock }) => {
    if (!spriteRef.current) return;
    const t = clock.getElapsedTime();
    const pulse = 0.92 + Math.sin(t * 1.5 + index * 0.9) * 0.08;
    const baseScale = tier === 1 ? 0.22 : 0.06;
    spriteRef.current.scale.setScalar(pulse * baseScale);
  });

  const handlePointerOver = useCallback((e) => {
    e.stopPropagation();
    if (onHover) {
      onHover({ name: country, stability, screenX: e.clientX, screenY: e.clientY });
    }
  }, [country, stability, onHover]);

  const handlePointerOut = useCallback((e) => {
    e.stopPropagation();
    if (onHoverEnd) onHoverEnd();
  }, [onHoverEnd]);

  const handlePointerMove = useCallback((e) => {
    if (onHover) {
      onHover({ name: country, stability, screenX: e.clientX, screenY: e.clientY });
    }
  }, [country, stability, onHover]);

  return (
    <sprite
      ref={spriteRef}
      position={position}
      onClick={(e) => { e.stopPropagation(); onClick(country); }}
      onPointerOver={handlePointerOver}
      onPointerOut={handlePointerOut}
      onPointerMove={handlePointerMove}
    >
      <spriteMaterial
        map={texture}
        opacity={nodeOpacity}
        transparent={true}
        depthWrite={false}
        blending={THREE.AdditiveBlending}
        toneMapped={false}
        sizeAttenuation={true}
      />
    </sprite>
  );
};


// Hardcoded static relationships for arcs
const STATIC_RELATIONSHIPS = [
  // ── USA ──
  { a: 'USA', b: 'United Kingdom', type: 'partner' },
  { a: 'USA', b: 'Canada',         type: 'partner' },
  { a: 'USA', b: 'India',          type: 'partner' },
  { a: 'USA', b: 'Japan',          type: 'partner' },
  { a: 'USA', b: 'Germany',        type: 'partner' },
  { a: 'USA', b: 'France',         type: 'partner' },
  { a: 'USA', b: 'China',          type: 'rival'   },
  { a: 'USA', b: 'Russia',         type: 'rival'   },
  { a: 'USA', b: 'Iran',           type: 'rival'   },
  { a: 'USA', b: 'North Korea',    type: 'rival'   },
  { a: 'USA', b: 'Venezuela',      type: 'rival'   },

  // ── RUSSIA ──
  { a: 'Russia', b: 'China',          type: 'partner' },
  { a: 'Russia', b: 'Belarus',        type: 'partner' },
  { a: 'Russia', b: 'Iran',           type: 'partner' },
  { a: 'Russia', b: 'Syria',          type: 'partner' },
  { a: 'Russia', b: 'North Korea',    type: 'partner' },
  { a: 'Russia', b: 'India',          type: 'partner' },
  { a: 'Russia', b: 'USA',            type: 'rival'   },
  { a: 'Russia', b: 'Ukraine',        type: 'rival'   },
  { a: 'Russia', b: 'Poland',         type: 'rival'   },
  { a: 'Russia', b: 'Germany',        type: 'rival'   },
  { a: 'Russia', b: 'United Kingdom', type: 'rival'   },
  { a: 'Russia', b: 'Japan',          type: 'rival'   },

  // ── CHINA ──
  { a: 'China', b: 'Russia',       type: 'partner' },
  { a: 'China', b: 'Pakistan',     type: 'partner' },
  { a: 'China', b: 'North Korea',  type: 'partner' },
  { a: 'China', b: 'Saudi Arabia', type: 'partner' },
  { a: 'China', b: 'Iran',         type: 'partner' },
  { a: 'China', b: 'India',        type: 'rival'   },
  { a: 'China', b: 'Japan',        type: 'rival'   },
  { a: 'China', b: 'South Korea',  type: 'rival'   },
  { a: 'China', b: 'Philippines',  type: 'rival'   },
  { a: 'China', b: 'Taiwan',       type: 'rival'   },

  // ── INDIA ──
  { a: 'India', b: 'Russia',       type: 'partner' },
  { a: 'India', b: 'USA',          type: 'partner' },
  { a: 'India', b: 'France',       type: 'partner' },
  { a: 'India', b: 'Japan',        type: 'partner' },
  { a: 'India', b: 'Australia',    type: 'partner' },
  { a: 'India', b: 'Bangladesh',   type: 'partner' },
  { a: 'India', b: 'UAE',          type: 'partner' },
  { a: 'India', b: 'Israel',       type: 'partner' },
  { a: 'India', b: 'China',        type: 'rival'   },
  { a: 'India', b: 'Pakistan',     type: 'rival'   },

  // ── UNITED KINGDOM ──
  { a: 'United Kingdom', b: 'USA',          type: 'partner' },
  { a: 'United Kingdom', b: 'France',       type: 'partner' },
  { a: 'United Kingdom', b: 'Germany',      type: 'partner' },
  { a: 'United Kingdom', b: 'Australia',    type: 'partner' },
  { a: 'United Kingdom', b: 'Canada',       type: 'partner' },
  { a: 'United Kingdom', b: 'Japan',        type: 'partner' },
  { a: 'United Kingdom', b: 'India',        type: 'partner' },
  { a: 'United Kingdom', b: 'Saudi Arabia', type: 'partner' },
  { a: 'United Kingdom', b: 'Russia',       type: 'rival'   },
  { a: 'United Kingdom', b: 'Iran',         type: 'rival'   },
  { a: 'United Kingdom', b: 'China',        type: 'rival'   },

  // ── GERMANY ──
  { a: 'Germany', b: 'France',      type: 'partner' },
  { a: 'Germany', b: 'Poland',      type: 'partner' },
  { a: 'Germany', b: 'Italy',       type: 'partner' },
  { a: 'Germany', b: 'USA',         type: 'partner' },
  { a: 'Germany', b: 'Ukraine',     type: 'partner' },
  { a: 'Germany', b: 'Japan',       type: 'partner' },
  { a: 'Germany', b: 'China',       type: 'partner' },
  { a: 'Germany', b: 'Russia',      type: 'rival'   },

  // ── FRANCE ──
  { a: 'France', b: 'Germany',        type: 'partner' },
  { a: 'France', b: 'United Kingdom', type: 'partner' },
  { a: 'France', b: 'Italy',          type: 'partner' },
  { a: 'France', b: 'Spain',          type: 'partner' },
  { a: 'France', b: 'USA',            type: 'partner' },
  { a: 'France', b: 'Morocco',        type: 'partner' },
  { a: 'France', b: 'Senegal',        type: 'partner' },
  { a: 'France', b: 'UAE',            type: 'partner' },
  { a: 'France', b: 'Saudi Arabia',   type: 'partner' },
  { a: 'France', b: 'India',          type: 'partner' },
  { a: 'France', b: 'Russia',         type: 'rival'   },
  { a: 'France', b: 'Algeria',        type: 'rival'   },

  // ── JAPAN ──
  { a: 'Japan', b: 'USA',           type: 'partner' },
  { a: 'Japan', b: 'South Korea',   type: 'partner' },
  { a: 'Japan', b: 'Australia',     type: 'partner' },
  { a: 'Japan', b: 'India',         type: 'partner' },
  { a: 'Japan', b: 'Philippines',   type: 'partner' },
  { a: 'Japan', b: 'Vietnam',       type: 'partner' },
  { a: 'Japan', b: 'United Kingdom',type: 'partner' },
  { a: 'Japan', b: 'Singapore',     type: 'partner' },
  { a: 'Japan', b: 'China',         type: 'rival'   },
  { a: 'Japan', b: 'Russia',        type: 'rival'   },
  { a: 'Japan', b: 'North Korea',   type: 'rival'   },

  // ── BRAZIL ──
  { a: 'Brazil', b: 'Argentina',    type: 'partner' },
  { a: 'Brazil', b: 'Colombia',     type: 'partner' },
  { a: 'Brazil', b: 'Chile',        type: 'partner' },
  { a: 'Brazil', b: 'USA',          type: 'partner' },
  { a: 'Brazil', b: 'China',        type: 'partner' },
  { a: 'Brazil', b: 'South Africa', type: 'partner' },
  { a: 'Brazil', b: 'India',        type: 'partner' },
  { a: 'Brazil', b: 'France',       type: 'partner' },
  { a: 'Brazil', b: 'Venezuela',    type: 'rival'   },

  // ── CANADA ──
  { a: 'Canada', b: 'USA',          type: 'partner' },
  { a: 'Canada', b: 'United Kingdom',type: 'partner' },
  { a: 'Canada', b: 'France',       type: 'partner' },
  { a: 'Canada', b: 'Australia',    type: 'partner' },
  { a: 'Canada', b: 'Germany',      type: 'partner' },
  { a: 'Canada', b: 'Japan',        type: 'partner' },
  { a: 'Canada', b: 'India',        type: 'partner' },
  { a: 'Canada', b: 'Russia',       type: 'rival'   },
  { a: 'Canada', b: 'China',        type: 'rival'   },

  // ── AUSTRALIA ──
  { a: 'Australia', b: 'USA',           type: 'partner' },
  { a: 'Australia', b: 'United Kingdom',type: 'partner' },
  { a: 'Australia', b: 'Japan',         type: 'partner' },
  { a: 'Australia', b: 'India',         type: 'partner' },
  { a: 'Australia', b: 'New Zealand',   type: 'partner' },
  { a: 'Australia', b: 'South Korea',   type: 'partner' },
  { a: 'Australia', b: 'Indonesia',     type: 'partner' },
  { a: 'Australia', b: 'Philippines',   type: 'partner' },
  { a: 'Australia', b: 'Singapore',     type: 'partner' },
  { a: 'Australia', b: 'China',         type: 'rival'   },
  { a: 'Australia', b: 'Russia',        type: 'rival'   },

  // ── SOUTH KOREA ──
  { a: 'South Korea', b: 'USA',          type: 'partner' },
  { a: 'South Korea', b: 'Japan',        type: 'partner' },
  { a: 'South Korea', b: 'Australia',    type: 'partner' },
  { a: 'South Korea', b: 'India',        type: 'partner' },
  { a: 'South Korea', b: 'Vietnam',      type: 'partner' },
  { a: 'South Korea', b: 'Indonesia',    type: 'partner' },
  { a: 'South Korea', b: 'United Kingdom',type: 'partner'},
  { a: 'South Korea', b: 'North Korea',  type: 'rival'   },
  { a: 'South Korea', b: 'China',        type: 'rival'   },
  { a: 'South Korea', b: 'Russia',       type: 'rival'   },

  // ── NORTH KOREA ──
  { a: 'North Korea', b: 'China',   type: 'partner' },
  { a: 'North Korea', b: 'Russia',  type: 'partner' },
  { a: 'North Korea', b: 'Iran',    type: 'partner' },
  { a: 'North Korea', b: 'South Korea', type: 'rival' },
  { a: 'North Korea', b: 'USA',     type: 'rival'   },
  { a: 'North Korea', b: 'Japan',   type: 'rival'   },

  // ── SAUDI ARABIA ──
  { a: 'Saudi Arabia', b: 'UAE',           type: 'partner' },
  { a: 'Saudi Arabia', b: 'Egypt',         type: 'partner' },
  { a: 'Saudi Arabia', b: 'Pakistan',      type: 'partner' },
  { a: 'Saudi Arabia', b: 'USA',           type: 'partner' },
  { a: 'Saudi Arabia', b: 'China',         type: 'partner' },
  { a: 'Saudi Arabia', b: 'India',         type: 'partner' },
  { a: 'Saudi Arabia', b: 'United Kingdom',type: 'partner' },
  { a: 'Saudi Arabia', b: 'France',        type: 'partner' },
  { a: 'Saudi Arabia', b: 'Iran',          type: 'rival'   },
  { a: 'Saudi Arabia', b: 'Yemen',         type: 'rival'   },
  { a: 'Saudi Arabia', b: 'Qatar',         type: 'rival'   },

  // ── IRAN ──
  { a: 'Iran', b: 'Russia',        type: 'partner' },
  { a: 'Iran', b: 'China',         type: 'partner' },
  { a: 'Iran', b: 'Syria',         type: 'partner' },
  { a: 'Iran', b: 'Iraq',          type: 'partner' },
  { a: 'Iran', b: 'Venezuela',     type: 'partner' },
  { a: 'Iran', b: 'North Korea',   type: 'partner' },
  { a: 'Iran', b: 'Saudi Arabia',  type: 'rival'   },
  { a: 'Iran', b: 'Israel',        type: 'rival'   },
  { a: 'Iran', b: 'USA',           type: 'rival'   },
  { a: 'Iran', b: 'UAE',           type: 'rival'   },
  { a: 'Iran', b: 'Afghanistan',   type: 'rival'   },

  // ── ISRAEL ──
  { a: 'Israel', b: 'USA',            type: 'partner' },
  { a: 'Israel', b: 'United Kingdom', type: 'partner' },
  { a: 'Israel', b: 'Germany',        type: 'partner' },
  { a: 'Israel', b: 'India',          type: 'partner' },
  { a: 'Israel', b: 'UAE',            type: 'partner' },
  { a: 'Israel', b: 'Saudi Arabia',   type: 'partner' },
  { a: 'Israel', b: 'Greece',         type: 'partner' },
  { a: 'Israel', b: 'Iran',           type: 'rival'   },
  { a: 'Israel', b: 'Syria',          type: 'rival'   },
  { a: 'Israel', b: 'Yemen',          type: 'rival'   },
  { a: 'Israel', b: 'Lebanon',        type: 'rival'   },

  // ── UKRAINE ──
  { a: 'Ukraine', b: 'USA',           type: 'partner' },
  { a: 'Ukraine', b: 'United Kingdom',type: 'partner' },
  { a: 'Ukraine', b: 'Germany',       type: 'partner' },
  { a: 'Ukraine', b: 'France',        type: 'partner' },
  { a: 'Ukraine', b: 'Poland',        type: 'partner' },
  { a: 'Ukraine', b: 'Canada',        type: 'partner' },
  { a: 'Ukraine', b: 'Australia',     type: 'partner' },
  { a: 'Ukraine', b: 'Japan',         type: 'partner' },
  { a: 'Ukraine', b: 'Russia',        type: 'rival'   },
  { a: 'Ukraine', b: 'Belarus',       type: 'rival'   },

  // ── PAKISTAN ──
  { a: 'Pakistan', b: 'China',        type: 'partner' },
  { a: 'Pakistan', b: 'Saudi Arabia', type: 'partner' },
  { a: 'Pakistan', b: 'Turkey',       type: 'partner' },
  { a: 'Pakistan', b: 'UAE',          type: 'partner' },
  { a: 'Pakistan', b: 'India',        type: 'rival'   },
  { a: 'Pakistan', b: 'Afghanistan',  type: 'rival'   },
  { a: 'Pakistan', b: 'USA',          type: 'rival'   },

  // ── TURKEY ──
  { a: 'Turkey', b: 'Russia',       type: 'partner' },
  { a: 'Turkey', b: 'Ukraine',      type: 'partner' },
  { a: 'Turkey', b: 'Qatar',        type: 'partner' },
  { a: 'Turkey', b: 'Pakistan',     type: 'partner' },
  { a: 'Turkey', b: 'Azerbaijan',   type: 'partner' },
  { a: 'Turkey', b: 'Somalia',      type: 'partner' },
  { a: 'Turkey', b: 'Libya',        type: 'partner' },
  { a: 'Turkey', b: 'Syria',        type: 'rival'   },
  { a: 'Turkey', b: 'UAE',          type: 'rival'   },
  { a: 'Turkey', b: 'Egypt',        type: 'rival'   },
  { a: 'Turkey', b: 'Saudi Arabia', type: 'rival'   },
  { a: 'Turkey', b: 'France',       type: 'rival'   },

  // ── INDONESIA ──
  { a: 'Indonesia', b: 'Malaysia',   type: 'partner' },
  { a: 'Indonesia', b: 'Singapore',  type: 'partner' },
  { a: 'Indonesia', b: 'Australia',  type: 'partner' },
  { a: 'Indonesia', b: 'Japan',      type: 'partner' },
  { a: 'Indonesia', b: 'South Korea',type: 'partner' },
  { a: 'Indonesia', b: 'India',      type: 'partner' },
  { a: 'Indonesia', b: 'USA',        type: 'partner' },
  { a: 'Indonesia', b: 'China',      type: 'rival'   },

  // ── EGYPT ──
  { a: 'Egypt', b: 'Saudi Arabia',  type: 'partner' },
  { a: 'Egypt', b: 'UAE',           type: 'partner' },
  { a: 'Egypt', b: 'USA',           type: 'partner' },
  { a: 'Egypt', b: 'France',        type: 'partner' },
  { a: 'Egypt', b: 'Greece',        type: 'partner' },
  { a: 'Egypt', b: 'Sudan',         type: 'partner' },
  { a: 'Egypt', b: 'Ethiopia',      type: 'rival'   },
  { a: 'Egypt', b: 'Libya',         type: 'rival'   },
  { a: 'Egypt', b: 'Qatar',         type: 'rival'   },
  { a: 'Egypt', b: 'Turkey',        type: 'rival'   },

  // ── NIGERIA ──
  { a: 'Nigeria', b: 'South Africa', type: 'partner' },
  { a: 'Nigeria', b: 'Ghana',        type: 'partner' },
  { a: 'Nigeria', b: 'USA',          type: 'partner' },
  { a: 'Nigeria', b: 'United Kingdom',type: 'partner'},
  { a: 'Nigeria', b: 'China',        type: 'partner' },
  { a: 'Nigeria', b: 'India',        type: 'partner' },
  { a: 'Nigeria', b: 'Niger',        type: 'rival'   },

  // ── SOUTH AFRICA ──
  { a: 'South Africa', b: 'Brazil',   type: 'partner' },
  { a: 'South Africa', b: 'India',    type: 'partner' },
  { a: 'South Africa', b: 'China',    type: 'partner' },
  { a: 'South Africa', b: 'Russia',   type: 'partner' },
  { a: 'South Africa', b: 'Nigeria',  type: 'partner' },
  { a: 'South Africa', b: 'Kenya',    type: 'partner' },
  { a: 'South Africa', b: 'Angola',   type: 'partner' },
  { a: 'South Africa', b: 'Tanzania', type: 'partner' },
  { a: 'South Africa', b: 'Zimbabwe', type: 'rival'   },

  // ── MEXICO ──
  { a: 'Mexico', b: 'USA',          type: 'partner' },
  { a: 'Mexico', b: 'Canada',       type: 'partner' },
  { a: 'Mexico', b: 'Brazil',       type: 'partner' },
  { a: 'Mexico', b: 'Argentina',    type: 'partner' },
  { a: 'Mexico', b: 'Colombia',     type: 'partner' },
  { a: 'Mexico', b: 'Spain',        type: 'partner' },
  { a: 'Mexico', b: 'China',        type: 'partner' },
  { a: 'Mexico', b: 'Germany',      type: 'partner' },
  { a: 'Mexico', b: 'Venezuela',    type: 'rival'   },
  { a: 'Mexico', b: 'Cuba',         type: 'rival'   },

  // ── ARGENTINA ──
  { a: 'Argentina', b: 'Brazil',    type: 'partner' },
  { a: 'Argentina', b: 'Chile',     type: 'partner' },
  { a: 'Argentina', b: 'Uruguay',   type: 'partner' },
  { a: 'Argentina', b: 'China',     type: 'partner' },
  { a: 'Argentina', b: 'Germany',   type: 'partner' },
  { a: 'Argentina', b: 'Spain',     type: 'partner' },
  { a: 'Argentina', b: 'USA',       type: 'partner' },
  { a: 'Argentina', b: 'Venezuela', type: 'rival'   },
  { a: 'Argentina', b: 'Peru',      type: 'rival'   },

  // ── SYRIA ──
  { a: 'Syria', b: 'Russia',        type: 'partner' },
  { a: 'Syria', b: 'Iran',          type: 'partner' },
  { a: 'Syria', b: 'North Korea',   type: 'partner' },
  { a: 'Syria', b: 'China',         type: 'partner' },
  { a: 'Syria', b: 'USA',           type: 'rival'   },
  { a: 'Syria', b: 'Israel',        type: 'rival'   },
  { a: 'Syria', b: 'Turkey',        type: 'rival'   },
  { a: 'Syria', b: 'Saudi Arabia',  type: 'rival'   },
  { a: 'Syria', b: 'Jordan',        type: 'rival'   },

  // ── YEMEN ──
  { a: 'Yemen', b: 'Iran',          type: 'partner' },
  { a: 'Yemen', b: 'Russia',        type: 'partner' },
  { a: 'Yemen', b: 'Saudi Arabia',  type: 'rival'   },
  { a: 'Yemen', b: 'UAE',           type: 'rival'   },
  { a: 'Yemen', b: 'USA',           type: 'rival'   },
  { a: 'Yemen', b: 'United Kingdom',type: 'rival'   },

  // ── AFGHANISTAN ──
  { a: 'Afghanistan', b: 'China',   type: 'partner' },
  { a: 'Afghanistan', b: 'Russia',  type: 'partner' },
  { a: 'Afghanistan', b: 'Iran',    type: 'rival'   },
  { a: 'Afghanistan', b: 'Pakistan',type: 'rival'   },
  { a: 'Afghanistan', b: 'USA',     type: 'rival'   },
  { a: 'Afghanistan', b: 'India',   type: 'rival'   },

  // ── VENEZUELA ──
  { a: 'Venezuela', b: 'Russia',    type: 'partner' },
  { a: 'Venezuela', b: 'China',     type: 'partner' },
  { a: 'Venezuela', b: 'Cuba',      type: 'partner' },
  { a: 'Venezuela', b: 'Iran',      type: 'partner' },
  { a: 'Venezuela', b: 'Nicaragua', type: 'partner' },
  { a: 'Venezuela', b: 'USA',       type: 'rival'   },
  { a: 'Venezuela', b: 'Colombia',  type: 'rival'   },
  { a: 'Venezuela', b: 'Brazil',    type: 'rival'   },

  // ── MYANMAR ──
  { a: 'Myanmar', b: 'China',       type: 'partner' },
  { a: 'Myanmar', b: 'Russia',      type: 'partner' },
  { a: 'Myanmar', b: 'India',       type: 'partner' },
  { a: 'Myanmar', b: 'Thailand',    type: 'partner' },
  { a: 'Myanmar', b: 'USA',         type: 'rival'   },
  { a: 'Myanmar', b: 'United Kingdom',type: 'rival' },
  { a: 'Myanmar', b: 'Australia',   type: 'rival'   },

  // ── TIER 2 RELATIONSHIPS ──

  // Italy
  { a: 'Italy', b: 'France',        type: 'partner' },
  { a: 'Italy', b: 'Germany',       type: 'partner' },
  { a: 'Italy', b: 'USA',           type: 'partner' },
  { a: 'Italy', b: 'Spain',         type: 'partner' },
  { a: 'Italy', b: 'Libya',         type: 'rival'   },

  // Spain
  { a: 'Spain', b: 'France',        type: 'partner' },
  { a: 'Spain', b: 'Germany',       type: 'partner' },
  { a: 'Spain', b: 'USA',           type: 'partner' },
  { a: 'Spain', b: 'Mexico',        type: 'partner' },
  { a: 'Spain', b: 'Morocco',       type: 'rival'   },

  // Poland
  { a: 'Poland', b: 'Ukraine',      type: 'partner' },
  { a: 'Poland', b: 'USA',          type: 'partner' },
  { a: 'Poland', b: 'Germany',      type: 'partner' },
  { a: 'Poland', b: 'United Kingdom',type: 'partner'},
  { a: 'Poland', b: 'Russia',       type: 'rival'   },
  { a: 'Poland', b: 'Belarus',      type: 'rival'   },

  // Netherlands
  { a: 'Netherlands', b: 'Germany', type: 'partner' },
  { a: 'Netherlands', b: 'USA',     type: 'partner' },
  { a: 'Netherlands', b: 'Belgium', type: 'partner' },
  { a: 'Netherlands', b: 'France',  type: 'partner' },
  { a: 'Netherlands', b: 'Russia',  type: 'rival'   },

  // Sweden
  { a: 'Sweden', b: 'Norway',       type: 'partner' },
  { a: 'Sweden', b: 'Finland',      type: 'partner' },
  { a: 'Sweden', b: 'USA',          type: 'partner' },
  { a: 'Sweden', b: 'Germany',      type: 'partner' },
  { a: 'Sweden', b: 'Russia',       type: 'rival'   },

  // Norway
  { a: 'Norway', b: 'Sweden',       type: 'partner' },
  { a: 'Norway', b: 'USA',          type: 'partner' },
  { a: 'Norway', b: 'United Kingdom',type: 'partner'},
  { a: 'Norway', b: 'Russia',       type: 'rival'   },

  // Greece
  { a: 'Greece', b: 'USA',          type: 'partner' },
  { a: 'Greece', b: 'France',       type: 'partner' },
  { a: 'Greece', b: 'Israel',       type: 'partner' },
  { a: 'Greece', b: 'Egypt',        type: 'partner' },
  { a: 'Greece', b: 'Serbia',       type: 'partner' },
  { a: 'Greece', b: 'Turkey',       type: 'rival'   },

  // UAE
  { a: 'UAE', b: 'Saudi Arabia',    type: 'partner' },
  { a: 'UAE', b: 'USA',             type: 'partner' },
  { a: 'UAE', b: 'United Kingdom',  type: 'partner' },
  { a: 'UAE', b: 'India',           type: 'partner' },
  { a: 'UAE', b: 'China',           type: 'partner' },
  { a: 'UAE', b: 'Israel',          type: 'partner' },
  { a: 'UAE', b: 'France',          type: 'partner' },
  { a: 'UAE', b: 'Qatar',           type: 'rival'   },
  { a: 'UAE', b: 'Iran',            type: 'rival'   },
  { a: 'UAE', b: 'Turkey',          type: 'rival'   },

  // Iraq
  { a: 'Iraq', b: 'Iran',           type: 'partner' },
  { a: 'Iraq', b: 'Russia',         type: 'partner' },
  { a: 'Iraq', b: 'China',          type: 'partner' },
  { a: 'Iraq', b: 'USA',            type: 'rival'   },
  { a: 'Iraq', b: 'Turkey',         type: 'rival'   },
  { a: 'Iraq', b: 'Israel',         type: 'rival'   },

  // Qatar
  { a: 'Qatar', b: 'Turkey',        type: 'partner' },
  { a: 'Qatar', b: 'Iran',          type: 'partner' },
  { a: 'Qatar', b: 'USA',           type: 'partner' },
  { a: 'Qatar', b: 'Saudi Arabia',  type: 'rival'   },
  { a: 'Qatar', b: 'UAE',           type: 'rival'   },

  // Libya
  { a: 'Libya', b: 'Turkey',        type: 'partner' },
  { a: 'Libya', b: 'Russia',        type: 'partner' },
  { a: 'Libya', b: 'Egypt',         type: 'rival'   },
  { a: 'Libya', b: 'UAE',           type: 'rival'   },
  { a: 'Libya', b: 'France',        type: 'rival'   },

  // Morocco
  { a: 'Morocco', b: 'France',      type: 'partner' },
  { a: 'Morocco', b: 'Spain',       type: 'partner' },
  { a: 'Morocco', b: 'USA',         type: 'partner' },
  { a: 'Morocco', b: 'Saudi Arabia',type: 'partner' },
  { a: 'Morocco', b: 'Algeria',     type: 'rival'   },

  // Algeria
  { a: 'Algeria', b: 'Russia',      type: 'partner' },
  { a: 'Algeria', b: 'China',       type: 'partner' },
  { a: 'Algeria', b: 'Italy',       type: 'partner' },
  { a: 'Algeria', b: 'Morocco',     type: 'rival'   },
  { a: 'Algeria', b: 'France',      type: 'rival'   },

  // Ethiopia
  { a: 'Ethiopia', b: 'China',      type: 'partner' },
  { a: 'Ethiopia', b: 'USA',        type: 'partner' },
  { a: 'Ethiopia', b: 'India',      type: 'partner' },
  { a: 'Ethiopia', b: 'Kenya',      type: 'partner' },
  { a: 'Ethiopia', b: 'Egypt',      type: 'rival'   },
  { a: 'Ethiopia', b: 'Eritrea',    type: 'rival'   },
  { a: 'Ethiopia', b: 'Sudan',      type: 'rival'   },

  // Kenya
  { a: 'Kenya', b: 'USA',           type: 'partner' },
  { a: 'Kenya', b: 'United Kingdom',type: 'partner' },
  { a: 'Kenya', b: 'China',         type: 'partner' },
  { a: 'Kenya', b: 'India',         type: 'partner' },
  { a: 'Kenya', b: 'Ethiopia',      type: 'partner' },
  { a: 'Kenya', b: 'Tanzania',      type: 'partner' },
  { a: 'Kenya', b: 'Somalia',       type: 'rival'   },

  // Kazakhstan
  { a: 'Kazakhstan', b: 'Russia',   type: 'partner' },
  { a: 'Kazakhstan', b: 'China',    type: 'partner' },
  { a: 'Kazakhstan', b: 'USA',      type: 'partner' },
  { a: 'Kazakhstan', b: 'Uzbekistan',type: 'partner'},
  { a: 'Kazakhstan', b: 'Turkey',   type: 'partner' },

  // Uzbekistan
  { a: 'Uzbekistan', b: 'Russia',   type: 'partner' },
  { a: 'Uzbekistan', b: 'China',    type: 'partner' },
  { a: 'Uzbekistan', b: 'Kazakhstan',type: 'partner'},
  { a: 'Uzbekistan', b: 'Turkey',   type: 'partner' },
  { a: 'Uzbekistan', b: 'Afghanistan',type: 'rival' },

  // Belarus
  { a: 'Belarus', b: 'Russia',      type: 'partner' },
  { a: 'Belarus', b: 'China',       type: 'partner' },
  { a: 'Belarus', b: 'Ukraine',     type: 'rival'   },
  { a: 'Belarus', b: 'Poland',      type: 'rival'   },
  { a: 'Belarus', b: 'Lithuania',   type: 'rival'   },

  // Vietnam
  { a: 'Vietnam', b: 'USA',         type: 'partner' },
  { a: 'Vietnam', b: 'Japan',       type: 'partner' },
  { a: 'Vietnam', b: 'India',       type: 'partner' },
  { a: 'Vietnam', b: 'Australia',   type: 'partner' },
  { a: 'Vietnam', b: 'South Korea', type: 'partner' },
  { a: 'Vietnam', b: 'Russia',      type: 'partner' },
  { a: 'Vietnam', b: 'China',       type: 'rival'   },

  // Thailand
  { a: 'Thailand', b: 'USA',        type: 'partner' },
  { a: 'Thailand', b: 'Japan',      type: 'partner' },
  { a: 'Thailand', b: 'China',      type: 'partner' },
  { a: 'Thailand', b: 'Australia',  type: 'partner' },
  { a: 'Thailand', b: 'Singapore',  type: 'partner' },
  { a: 'Thailand', b: 'Malaysia',   type: 'partner' },
  { a: 'Thailand', b: 'Myanmar',    type: 'rival'   },

  // Malaysia
  { a: 'Malaysia', b: 'Indonesia',  type: 'partner' },
  { a: 'Malaysia', b: 'Singapore',  type: 'partner' },
  { a: 'Malaysia', b: 'China',      type: 'partner' },
  { a: 'Malaysia', b: 'Japan',      type: 'partner' },
  { a: 'Malaysia', b: 'USA',        type: 'partner' },
  { a: 'Malaysia', b: 'Australia',  type: 'partner' },

  // Philippines
  { a: 'Philippines', b: 'USA',     type: 'partner' },
  { a: 'Philippines', b: 'Japan',   type: 'partner' },
  { a: 'Philippines', b: 'Australia',type: 'partner'},
  { a: 'Philippines', b: 'South Korea',type: 'partner'},
  { a: 'Philippines', b: 'Vietnam', type: 'partner' },
  { a: 'Philippines', b: 'China',   type: 'rival'   },

  // Bangladesh
  { a: 'Bangladesh', b: 'India',    type: 'partner' },
  { a: 'Bangladesh', b: 'China',    type: 'partner' },
  { a: 'Bangladesh', b: 'Japan',    type: 'partner' },
  { a: 'Bangladesh', b: 'USA',      type: 'partner' },
  { a: 'Bangladesh', b: 'Pakistan', type: 'rival'   },

  // Colombia
  { a: 'Colombia', b: 'USA',        type: 'partner' },
  { a: 'Colombia', b: 'Brazil',     type: 'partner' },
  { a: 'Colombia', b: 'Mexico',     type: 'partner' },
  { a: 'Colombia', b: 'Peru',       type: 'partner' },
  { a: 'Colombia', b: 'Venezuela',  type: 'rival'   },
  { a: 'Colombia', b: 'Ecuador',    type: 'rival'   },

  // Chile
  { a: 'Chile', b: 'Brazil',        type: 'partner' },
  { a: 'Chile', b: 'Argentina',     type: 'partner' },
  { a: 'Chile', b: 'USA',           type: 'partner' },
  { a: 'Chile', b: 'China',         type: 'partner' },
  { a: 'Chile', b: 'Australia',     type: 'partner' },
  { a: 'Chile', b: 'Peru',          type: 'rival'   },
  { a: 'Chile', b: 'Bolivia',       type: 'rival'   },

  // Peru
  { a: 'Peru', b: 'Brazil',         type: 'partner' },
  { a: 'Peru', b: 'Chile',          type: 'rival'   },
  { a: 'Peru', b: 'Colombia',       type: 'partner' },
  { a: 'Peru', b: 'USA',            type: 'partner' },
  { a: 'Peru', b: 'China',          type: 'partner' },

  // Cuba
  { a: 'Cuba', b: 'Russia',         type: 'partner' },
  { a: 'Cuba', b: 'China',          type: 'partner' },
  { a: 'Cuba', b: 'Venezuela',      type: 'partner' },
  { a: 'Cuba', b: 'Iran',           type: 'partner' },
  { a: 'Cuba', b: 'USA',            type: 'rival'   },

  // Singapore
  { a: 'Singapore', b: 'USA',       type: 'partner' },
  { a: 'Singapore', b: 'Japan',     type: 'partner' },
  { a: 'Singapore', b: 'Australia', type: 'partner' },
  { a: 'Singapore', b: 'India',     type: 'partner' },
  { a: 'Singapore', b: 'China',     type: 'partner' },
  { a: 'Singapore', b: 'Malaysia',  type: 'partner' },
  { a: 'Singapore', b: 'South Korea',type: 'partner'},

  // Taiwan
  { a: 'Taiwan', b: 'USA',          type: 'partner' },
  { a: 'Taiwan', b: 'Japan',        type: 'partner' },
  { a: 'Taiwan', b: 'Australia',    type: 'partner' },
  { a: 'Taiwan', b: 'South Korea',  type: 'partner' },
  { a: 'Taiwan', b: 'China',        type: 'rival'   },

  // New Zealand
  { a: 'New Zealand', b: 'Australia',type: 'partner'},
  { a: 'New Zealand', b: 'USA',     type: 'partner' },
  { a: 'New Zealand', b: 'United Kingdom',type: 'partner'},
  { a: 'New Zealand', b: 'Japan',   type: 'partner' },
  { a: 'New Zealand', b: 'China',   type: 'rival'   },

  // Serbia
  { a: 'Serbia', b: 'Russia',       type: 'partner' },
  { a: 'Serbia', b: 'China',        type: 'partner' },
  { a: 'Serbia', b: 'Hungary',      type: 'partner' },
  { a: 'Serbia', b: 'Greece',       type: 'partner' },
  { a: 'Serbia', b: 'Kosovo',       type: 'rival'   },
  { a: 'Serbia', b: 'Croatia',      type: 'rival'   },

  // Romania
  { a: 'Romania', b: 'USA',         type: 'partner' },
  { a: 'Romania', b: 'Poland',      type: 'partner' },
  { a: 'Romania', b: 'Germany',     type: 'partner' },
  { a: 'Romania', b: 'Ukraine',     type: 'partner' },
  { a: 'Romania', b: 'Moldova',     type: 'partner' },
  { a: 'Romania', b: 'Russia',      type: 'rival'   },

  // Sudan
  { a: 'Sudan', b: 'Egypt',         type: 'partner' },
  { a: 'Sudan', b: 'UAE',           type: 'partner' },
  { a: 'Sudan', b: 'Russia',        type: 'partner' },
  { a: 'Sudan', b: 'Ethiopia',      type: 'rival'   },
  { a: 'Sudan', b: 'South Sudan',   type: 'rival'   },
  { a: 'Sudan', b: 'USA',           type: 'rival'   },

  // Angola
  { a: 'Angola', b: 'China',        type: 'partner' },
  { a: 'Angola', b: 'USA',          type: 'partner' },
  { a: 'Angola', b: 'Brazil',       type: 'partner' },
  { a: 'Angola', b: 'South Africa', type: 'partner' },
  { a: 'Angola', b: 'Russia',       type: 'partner' },

  // Ghana
  { a: 'Ghana', b: 'USA',           type: 'partner' },
  { a: 'Ghana', b: 'United Kingdom',type: 'partner' },
  { a: 'Ghana', b: 'China',         type: 'partner' },
  { a: 'Ghana', b: 'Nigeria',       type: 'partner' },
  { a: 'Ghana', b: 'France',        type: 'partner' },

  // Tanzania
  { a: 'Tanzania', b: 'Kenya',      type: 'partner' },
  { a: 'Tanzania', b: 'South Africa',type: 'partner'},
  { a: 'Tanzania', b: 'China',      type: 'partner' },
  { a: 'Tanzania', b: 'USA',        type: 'partner' },

  // Jordan
  { a: 'Jordan', b: 'USA',          type: 'partner' },
  { a: 'Jordan', b: 'Saudi Arabia', type: 'partner' },
  { a: 'Jordan', b: 'Egypt',        type: 'partner' },
  { a: 'Jordan', b: 'United Kingdom',type: 'partner'},
  { a: 'Jordan', b: 'UAE',          type: 'partner' },
  { a: 'Jordan', b: 'Iran',         type: 'rival'   },
  { a: 'Jordan', b: 'Syria',        type: 'rival'   },

  // Lebanon
  { a: 'Lebanon', b: 'France',      type: 'partner' },
  { a: 'Lebanon', b: 'Iran',        type: 'partner' },
  { a: 'Lebanon', b: 'Syria',       type: 'partner' },
  { a: 'Lebanon', b: 'Israel',      type: 'rival'   },
  { a: 'Lebanon', b: 'Saudi Arabia',type: 'rival'   },
  { a: 'Lebanon', b: 'USA',         type: 'rival'   },

  // Switzerland
  { a: 'Switzerland', b: 'Germany', type: 'partner' },
  { a: 'Switzerland', b: 'France',  type: 'partner' },
  { a: 'Switzerland', b: 'Italy',   type: 'partner' },
  { a: 'Switzerland', b: 'USA',     type: 'partner' },
  { a: 'Switzerland', b: 'China',   type: 'partner' },

  // Belgium
  { a: 'Belgium', b: 'Netherlands', type: 'partner' },
  { a: 'Belgium', b: 'France',      type: 'partner' },
  { a: 'Belgium', b: 'Germany',     type: 'partner' },
  { a: 'Belgium', b: 'USA',         type: 'partner' },
  { a: 'Belgium', b: 'Luxembourg',  type: 'partner' },
];

const COUNTRY_ALIASES = {
  'United States of America': 'USA',
  'United States': 'USA',
  'US': 'USA',
  'UK': 'United Kingdom',
  'Great Britain': 'United Kingdom',
  'Britain': 'United Kingdom',
};

// The backend sends upper-case names; COUNTRIES is keyed in title case
const toCountryKey = (countryName) => {
  const name = COUNTRY_ALIASES[countryName] || countryName;
  if (COUNTRIES[name]) return name;
  const upper = name?.toUpperCase();
  return Object.keys(COUNTRIES).find(key => key.toUpperCase() === upper)
    || COUNTRY_ALIASES[upper] || name;
};

const getCountryCoordinates = (countryName) => COUNTRIES[toCountryKey(countryName)];

const ArcLine = ({ start, end, color = '#ffaa33', animated = true, index = 0 }) => {
  const flowLineRefA = useRef();
  const flowLineRefB = useRef();

  const points = useMemo(() => {
    const mid = new THREE.Vector3()
      .addVectors(start, end)
      .normalize()
      .multiplyScalar(start.length() + 0.8 + Math.random() * 0.4);
    const curve = new THREE.QuadraticBezierCurve3(
      new THREE.Vector3(...start),
      mid,
      new THREE.Vector3(...end)
    );
    return curve.getPoints(80);
  }, [start, end]);

  useFrame((_, delta) => {
    if (!animated) return;

    const materialA = flowLineRefA.current?.material;
    const materialB = flowLineRefB.current?.material;
    const speed = 0.65 + (index % 5) * 0.05;

    if (materialA?.uniforms?.dashOffset) {
      materialA.uniforms.dashOffset.value -= delta * speed;
    }
    if (materialB?.uniforms?.dashOffset) {
      materialB.uniforms.dashOffset.value -= delta * (speed * 0.7);
    }
  });

  return (
    <>
      <Line
        points={points}
        color={color}
        lineWidth={1.0}
        transparent
        opacity={0.45}
        blending={THREE.AdditiveBlending}
        depthWrite={false}
        toneMapped={false}
      />
      <Line
        points={points}
        color={color}
        lineWidth={3.5}
        transparent
        opacity={0.14}
        blending={THREE.AdditiveBlending}
        depthWrite={false}
        toneMapped={false}
      />
      <Line
        ref={flowLineRefA}
        points={points}
        color={color}
        lineWidth={2.3}
        transparent
        opacity={0.36}
        dashed
        dashScale={2}
        dashSize={0.22}
        gapSize={1.25}
        dashOffset={Math.random()}
        blending={THREE.AdditiveBlending}
        depthWrite={false}
        toneMapped={false}
      />
      <Line
        ref={flowLineRefB}
        points={points}
        color={color}
        lineWidth={1.5}
        transparent
        opacity={0.24}
        dashed
        dashScale={2.6}
        dashSize={0.16}
        gapSize={1.65}
        dashOffset={Math.random() * 0.7}
        blending={THREE.AdditiveBlending}
        depthWrite={false}
        toneMapped={false}
      />
    </>
  );
};


const Scene = ({ countryBaselines, onCountryClick, activeRelationship, onHover, onHoverEnd }) => {
  const groupRef = useRef();
  const rotatingGroupRef = useRef();
  const controlsRef = useRef();
  const cameraDistRef = useRef(6);
  const lastCameraDistRef = useRef(6);
  const cloudsMeshRef = useRef();
  const cloudsRotationRef = useRef(0);
  const resumeAutoRotateAtRef = useRef(0);
  const [cloudsTexture, setCloudsTexture] = useState(null);
  const [selectedCountry, setSelectedCountry] = useState(null);
  const [cameraDist, setCameraDist] = useState(6);
  const globeCenterX = 0;

  const [earthTexture, nightTexture] = useLoader(THREE.TextureLoader, [
    'https://unpkg.com/three-globe/example/img/earth-blue-marble.jpg',
    'https://unpkg.com/three-globe/example/img/earth-night.jpg',
  ]);

  useEffect(() => {
    const loader = new THREE.TextureLoader();
    loader.load(
      'https://unpkg.com/three-globe/example/img/earth-clouds.png',
      (texture) => {
        setCloudsTexture(texture);
      },
      undefined,
      () => {
        setCloudsTexture(null);
      }
    );
  }, []);

  const starPositions = useMemo(() => {
    const positions = new Float32Array(2000 * 3);
    for (let i = 0; i < 2000; i++) {
      const vertex = new THREE.Vector3(
        (Math.random() - 0.5) * 2,
        (Math.random() - 0.5) * 2,
        (Math.random() - 0.5) * 2
      ).normalize().multiplyScalar(80);
      vertex.toArray(positions, i * 3);
    }
    return positions;
  }, []);

  useEffect(() => {
    if (!controlsRef.current) return;
    controlsRef.current.target.set(globeCenterX, 0, 0);
    controlsRef.current.update();
  }, [globeCenterX]);

  useFrame((state, delta) => {
    if (!groupRef.current || !rotatingGroupRef.current) return;

    const now = Date.now() / 1000;
    if (now >= resumeAutoRotateAtRef.current) {
      rotatingGroupRef.current.rotation.y += delta * 0.06;
    }

    cloudsRotationRef.current += 0.00012;
    if (cloudsMeshRef.current) {
      cloudsMeshRef.current.rotation.y += 0.00012;
    }

    const dist = state.camera.position.length();
    cameraDistRef.current = dist;
    if (Math.abs(dist - lastCameraDistRef.current) > 0.05) {
      lastCameraDistRef.current = dist;
      setCameraDist(dist);
    }
  });

  const handleCountryClick = (countryName) => {
    setSelectedCountry(countryName);
    onCountryClick(countryName);
  };

  const countryData = useMemo(() => {
    return countryBaselines
      .filter(base => COUNTRIES[toCountryKey(base.name)])
      .map(base => ({
        ...base,
        name: toCountryKey(base.name),
        coords: COUNTRIES[toCountryKey(base.name)],
        tier: COUNTRIES[toCountryKey(base.name)].tier,
      }));
  }, [countryBaselines]);

  const selectedPosition = useMemo(() => {
      if (!selectedCountry) return null;
      const country = getCountryCoordinates(selectedCountry);
      if (!country) return null;
      return latLonToVector3(country.lat, country.lon, 2.02);
  }, [selectedCountry]);

  const activeArc = useMemo(() => {
    if (!activeRelationship) return null;
    const countryA = toCountryKey(activeRelationship.countryA);
    const countryB = toCountryKey(activeRelationship.countryB);
    const coordsA = getCountryCoordinates(countryA);
    const coordsB = getCountryCoordinates(countryB);

    if (!coordsA || !coordsB) return null;

    return {
      coordsA,
      coordsB,
      stabilityScore: activeRelationship.stabilityScore,
    };
  }, [activeRelationship]);

  const visibleRelationships = useMemo(() => {
    const filtered = STATIC_RELATIONSHIPS.filter((rel) => {
      const tierA = COUNTRIES[rel.a]?.tier || 3;
      const tierB = COUNTRIES[rel.b]?.tier || 3;
      const dist = cameraDist;
      if (dist > 4.5) {
        return tierA === 1 && tierB === 1;
      }
      return tierA <= 2 && tierB <= 2;
    });

    const seenPairs = new Set();
    return filtered.filter((rel) => {
      const a = toCountryKey(rel.a);
      const b = toCountryKey(rel.b);
      const pairKey = a < b ? `${a}__${b}` : `${b}__${a}`;
      if (seenPairs.has(pairKey)) return false;
      seenPairs.add(pairKey);
      return true;
    });
  }, [cameraDist]);

  return (
    <>
      <points>
        <bufferGeometry>
          <bufferAttribute 
            attach="attributes-position" 
            args={[starPositions, 3]} 
          />
        </bufferGeometry>
        <pointsMaterial size={0.15} color="white" sizeAttenuation />
      </points>
      <group ref={groupRef} position={[globeCenterX, 0, 0]}>
        <group ref={rotatingGroupRef}>
        <ambientLight intensity={1.2} color="#ffffff" />
        <directionalLight
          position={[3, 1, 10]}
          intensity={4.5}
          color="#ffffff"
        />
        <directionalLight
          position={[-2, 3, 7]}
          intensity={1.5}
          color="#f0f4ff"
        />
        <directionalLight
          position={[-5, -2, 5]}
          intensity={0.8}
          color="#e8eeff"
        />
        <directionalLight
          position={[2, -4, 6]}
          intensity={0.6}
          color="#f0f0ff"
        />
        <directionalLight
          position={[0, 0, -5]}
          intensity={0.3}
          color="#8899bb"
        />
        <mesh>
          <sphereGeometry args={[2.0, 128, 128]} />
          <meshPhongMaterial
            map={earthTexture}
            shininess={15}
            specular={new THREE.Color(0x222233)}
          />
        </mesh>
        <mesh>
          <sphereGeometry args={[2.002, 128, 128]} />
          <meshBasicMaterial
            map={nightTexture}
            blending={THREE.AdditiveBlending}
            opacity={0.08}
            transparent={true}
            depthWrite={false}
          />
        </mesh>
        {cloudsTexture && (
          <mesh ref={cloudsMeshRef} rotation={[0, cloudsRotationRef.current, 0]}>
            <sphereGeometry args={[2.03, 64, 64]} />
            <meshPhongMaterial
              map={cloudsTexture}
              transparent={true}
              opacity={0.35}
              depthWrite={false}
              blending={THREE.NormalBlending}
            />
          </mesh>
        )}
        <mesh>
          {/* Atmosphere Layer 1 - crisp blue limb */}
          <sphereGeometry args={[2.04, 128, 128]} />
          <meshBasicMaterial
            color="#6699dd"
            transparent={true}
            opacity={0.08}
            side={THREE.BackSide}
            blending={THREE.AdditiveBlending}
            depthWrite={false}
          />
        </mesh>
        {/* Atmosphere Layer 2 - soft outer glow */}
        <mesh>
          <sphereGeometry args={[2.10, 128, 128]} />
          <meshBasicMaterial
            color="#4466aa"
            transparent={true}
            opacity={0.04}
            side={THREE.BackSide}
            blending={THREE.AdditiveBlending}
            depthWrite={false}
          />
        </mesh>
        {/* Atmosphere Layer 3 - wide faint haze */}
        <mesh>
          <sphereGeometry args={[2.18, 128, 128]} />
          <meshBasicMaterial
            color="#334488"
            transparent={true}
            opacity={0.02}
            side={THREE.BackSide}
            blending={THREE.AdditiveBlending}
            depthWrite={false}
          />
        </mesh>
        {countryData.map((country, index) => {
          const tier = COUNTRIES[country.name]?.tier || 3;
          if (tier === 3) return null;

          const dist = cameraDist;

          // Tier 1: always fully visible
          // Tier 2: fade in below distance 4.2, fully hidden above 4.8
          let nodeOpacity = 1.0;
          if (tier === 2) {
            if (dist > 4.8) nodeOpacity = 0;
            else if (dist > 4.2) nodeOpacity = 1 - ((dist - 4.2) / 0.6);
            else nodeOpacity = 1.0;
          }

          if (nodeOpacity <= 0) return null;

          const pos = latLonToVector3(
            COUNTRIES[country.name].lat,
            COUNTRIES[country.name].lon,
            2.05
          );

          return (
            <CountryNode
              key={country.name}
              country={country.name}
              position={pos}
              stability={country.stability}
              onClick={handleCountryClick}
              onHover={onHover}
              onHoverEnd={onHoverEnd}
              index={index}
              nodeOpacity={nodeOpacity}
              tier={tier}
            />
          );
        })}
        {/* Animated static relationship arcs when a country is selected */}
        {selectedCountry && visibleRelationships
          .filter((r) => {
            const selectedKey = toCountryKey(selectedCountry);
            return r.a === selectedKey || r.b === selectedKey;
          })
          .map((rel, i) => {
            const countryA = getCountryCoordinates(rel.a);
            const countryB = getCountryCoordinates(rel.b);
            if (!countryA || !countryB) return null;
            const posA = latLonToVector3(countryA.lat, countryA.lon, 2.05);
            const posB = latLonToVector3(countryB.lat, countryB.lon, 2.05);
            return (
              <ArcLine
                key={i}
                start={posA}
                end={posB}
                color={rel.type === 'partner' ? '#7a5810' : '#701420'}
                animated={true}
                index={i}
              />
            );
          })}

        {/* Animated arc for active relationship */}
        {activeArc && (
          <ArcLine
            start={latLonToVector3(activeArc.coordsA.lat, activeArc.coordsA.lon, 2.05)}
            end={latLonToVector3(activeArc.coordsB.lat, activeArc.coordsB.lon, 2.05)}
            color={getArcColor(activeArc.stabilityScore)}
            animated={true}
            index={99}
          />
        )}
        </group>
        <OrbitControls
          ref={controlsRef}
          enablePan={false}
          minDistance={2.8}
          maxDistance={7}
          minPolarAngle={Math.PI * 0.15}
          maxPolarAngle={Math.PI * 0.85}
          rotateSpeed={0.35}
          dampingFactor={0.12}
          enableDamping
          onStart={() => {
            const now = Date.now() / 1000;
            resumeAutoRotateAtRef.current = now + 5;
          }}
          onEnd={() => {
            const now = Date.now() / 1000;
            resumeAutoRotateAtRef.current = now + 5;
          }}
          onChange={() => {
            const now = Date.now() / 1000;
            resumeAutoRotateAtRef.current = now + 5;
          }}
        />
      </group>
    </>
  );
};

const getStatusLabel = (stability) => {
  const text = STABILITY_COLOR(stability, ['STABLE', 'ELEVATED', 'CRITICAL']);
  return { text, color: STABILITY_COLOR(stability) };
};

const GlobeTooltip = ({ data }) => {
  if (!data) return null;
  const status = getStatusLabel(data.stability);
  const stabilityColor = status.color;

  return (
    <div
      style={{
        position: 'fixed',
        left: data.screenX + 16,
        top: data.screenY - 20,
        zIndex: 25,
        pointerEvents: 'none',
        backgroundColor: 'rgba(5, 5, 20, 0.95)',
        border: '1px solid rgba(0, 212, 170, 0.2)',
        padding: '10px 14px',
        minWidth: '160px',
        fontFamily: "'Space Grotesk', sans-serif",
        boxShadow: '0 4px 20px rgba(0, 0, 0, 0.5), 0 0 15px rgba(0, 212, 170, 0.05)',
      }}
    >
      <div style={{
        fontSize: '13px',
        fontWeight: 700,
        color: '#e2e8f0',
        letterSpacing: '1px',
        marginBottom: '6px',
        textTransform: 'uppercase',
      }}>
        {data.name}
      </div>
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: '8px',
        marginBottom: '6px',
      }}>
        <span style={{
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: '11px',
          color: '#94a3b8',
          letterSpacing: '0.5px',
        }}>
          STABILITY:
        </span>
        <span style={{
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: '14px',
          fontWeight: 700,
          color: stabilityColor,
        }}>
          {Math.round(data.stability)}
        </span>
        <span style={{
          fontSize: '9px',
          fontWeight: 700,
          letterSpacing: '1.5px',
          color: status.color,
          backgroundColor: status.color + '18',
          padding: '2px 6px',
          textTransform: 'uppercase',
        }}>
          {status.text}
        </span>
      </div>
      <div style={{
        fontSize: '10px',
        color: '#64748b',
        fontFamily: "'JetBrains Mono', monospace",
        letterSpacing: '0.5px',
      }}>
        Click to select
      </div>
    </div>
  );
};

export default function Globe({ countryBaselines, activeRelationship, onCountryClick, queryResult }) {
  const [hoveredCountry, setHoveredCountry] = useState(null);

  const handleHover = useCallback((data) => {
    setHoveredCountry(data);
  }, []);

  const handleHoverEnd = useCallback(() => {
    setHoveredCountry(null);
  }, []);

  return (
    <>
      <Canvas
        camera={{ position: [0, 0.3, 5], fov: 45 }}
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: '100%',
          height: '100%',
          background: '#000000',
          transition: 'all 0.8s cubic-bezier(0.4, 0, 0.2, 1)'
        }}
        gl={{ antialias: true, toneMapping: THREE.NoToneMapping }}
      >
        <Scene
          countryBaselines={countryBaselines}
          activeRelationship={activeRelationship}
          onCountryClick={onCountryClick}
          queryResult={queryResult}
          onHover={handleHover}
          onHoverEnd={handleHoverEnd}
        />
      </Canvas>
      <GlobeTooltip data={hoveredCountry} />
    </>
  );
}

const COUNTRIES = {
  // ── TIER 1 — Always visible (30 major powers) ──
  'USA':             { lat: 37.09,  lon: -95.71,  tier: 1 },
  'Russia':          { lat: 61.52,  lon: 105.31,  tier: 1 },
  'China':           { lat: 35.86,  lon: 104.19,  tier: 1 },
  'India':           { lat: 20.59,  lon: 78.96,   tier: 1 },
  'United Kingdom':  { lat: 51.50,  lon: -0.12,   tier: 1 },
  'Germany':         { lat: 52.52,  lon: 13.40,   tier: 1 },
  'France':          { lat: 48.85,  lon: 2.35,    tier: 1 },
  'Japan':           { lat: 35.68,  lon: 139.69,  tier: 1 },
  'Brazil':          { lat: -15.78, lon: -47.93,  tier: 1 },
  'Canada':          { lat: 45.42,  lon: -75.69,  tier: 1 },
  'Australia':       { lat: -35.28, lon: 149.13,  tier: 1 },
  'South Korea':     { lat: 37.56,  lon: 126.97,  tier: 1 },
  'North Korea':     { lat: 39.03,  lon: 125.75,  tier: 1 },
  'Saudi Arabia':    { lat: 24.68,  lon: 46.72,   tier: 1 },
  'Iran':            { lat: 35.69,  lon: 51.42,   tier: 1 },
  'Israel':          { lat: 31.77,  lon: 35.21,   tier: 1 },
  'Ukraine':         { lat: 50.45,  lon: 30.52,   tier: 1 },
  'Pakistan':        { lat: 33.72,  lon: 73.04,   tier: 1 },
  'Turkey':          { lat: 39.93,  lon: 32.86,   tier: 1 },
  'Indonesia':       { lat: -6.21,  lon: 106.85,  tier: 1 },
  'Egypt':           { lat: 30.06,  lon: 31.24,   tier: 1 },
  'Nigeria':         { lat: 9.07,   lon: 7.40,    tier: 1 },
  'South Africa':    { lat: -25.74, lon: 28.19,   tier: 1 },
  'Mexico':          { lat: 19.43,  lon: -99.13,  tier: 1 },
  'Argentina':       { lat: -34.61, lon: -58.38,  tier: 1 },
  'Syria':           { lat: 33.51,  lon: 36.29,   tier: 1 },
  'Yemen':           { lat: 15.35,  lon: 44.20,   tier: 1 },
  'Afghanistan':     { lat: 34.52,  lon: 69.18,   tier: 1 },
  'Venezuela':       { lat: 10.48,  lon: -66.87,  tier: 1 },
  'Myanmar':         { lat: 19.75,  lon: 96.07,   tier: 1 },

  // ── TIER 2 — Visible when zoomed in ──
  'Italy':           { lat: 41.90,  lon: 12.49,   tier: 2 },
  'Spain':           { lat: 40.42,  lon: -3.70,   tier: 2 },
  'Poland':          { lat: 52.23,  lon: 21.01,   tier: 2 },
  'Netherlands':     { lat: 52.37,  lon: 4.90,    tier: 2 },
  'Sweden':          { lat: 59.33,  lon: 18.07,   tier: 2 },
  'Norway':          { lat: 59.91,  lon: 10.75,   tier: 2 },
  'Switzerland':     { lat: 46.95,  lon: 7.45,    tier: 2 },
  'Belgium':         { lat: 50.85,  lon: 4.35,    tier: 2 },
  'Greece':          { lat: 37.98,  lon: 23.73,   tier: 2 },
  'Romania':         { lat: 44.43,  lon: 26.10,   tier: 2 },
  'Serbia':          { lat: 44.80,  lon: 20.46,   tier: 2 },
  'UAE':             { lat: 24.45,  lon: 54.38,   tier: 2 },
  'Iraq':            { lat: 33.34,  lon: 44.40,   tier: 2 },
  'Qatar':           { lat: 25.28,  lon: 51.53,   tier: 2 },
  'Jordan':          { lat: 31.95,  lon: 35.93,   tier: 2 },
  'Lebanon':         { lat: 33.89,  lon: 35.50,   tier: 2 },
  'Libya':           { lat: 32.90,  lon: 13.18,   tier: 2 },
  'Morocco':         { lat: 34.02,  lon: -6.84,   tier: 2 },
  'Algeria':         { lat: 36.74,  lon: 3.06,    tier: 2 },
  'Sudan':           { lat: 15.55,  lon: 32.53,   tier: 2 },
  'Ethiopia':        { lat: 9.02,   lon: 38.74,   tier: 2 },
  'Kenya':           { lat: -1.29,  lon: 36.82,   tier: 2 },
  'Angola':          { lat: -8.84,  lon: 13.23,   tier: 2 },
  'Ghana':           { lat: 5.56,   lon: -0.20,   tier: 2 },
  'Tanzania':        { lat: -6.17,  lon: 35.74,   tier: 2 },
  'Kazakhstan':      { lat: 51.18,  lon: 71.45,   tier: 2 },
  'Uzbekistan':      { lat: 41.30,  lon: 69.24,   tier: 2 },
  'Belarus':         { lat: 53.90,  lon: 27.56,   tier: 2 },
  'Vietnam':         { lat: 21.03,  lon: 105.85,  tier: 2 },
  'Thailand':        { lat: 13.75,  lon: 100.52,  tier: 2 },
  'Malaysia':        { lat: 3.14,   lon: 101.69,  tier: 2 },
  'Philippines':     { lat: 14.60,  lon: 120.98,  tier: 2 },
  'Bangladesh':      { lat: 23.81,  lon: 90.41,   tier: 2 },
  'Colombia':        { lat: 4.71,   lon: -74.07,  tier: 2 },
  'Chile':           { lat: -33.46, lon: -70.65,  tier: 2 },
  'Peru':            { lat: -12.04, lon: -77.03,  tier: 2 },
  'Cuba':            { lat: 23.13,  lon: -82.38,  tier: 2 },
  'New Zealand':     { lat: -41.29, lon: 174.78,  tier: 2 },
  'Singapore':       { lat: 1.35,   lon: 103.82,  tier: 2 },
  'Taiwan':          { lat: 25.04,  lon: 121.56,  tier: 2 },
};

function latLonToVector3(lat, lon, radius) {
  const phi = (90 - lat) * (Math.PI / 180);
  const theta = (lon + 180) * (Math.PI / 180);
  const x = -(radius * Math.sin(phi) * Math.cos(theta));
  const y = radius * Math.cos(phi);
  const z = radius * Math.sin(phi) * Math.sin(theta);
  return new THREE.Vector3(x, y, z);
}


