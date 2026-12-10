#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d); trap 'rm -rf "$out"' EXIT
src=app/src/main/java/com/blockworld
javac --release 8 -encoding UTF-8 -d "$out" "$src"/{Block,BlockRegistry,Item,Inventory,CraftingSystem,WorldGenerator,ChunkManager,SaveManager,CameraController,Player,PlayerController,Mob,MobAI,GameEngine}.java tests/CoreTest.java
java -cp "$out" com.blockworld.CoreTest
