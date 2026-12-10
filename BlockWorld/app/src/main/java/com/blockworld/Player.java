package com.blockworld;
public final class Player {public float x,y,z,vy,health=20,hunger=20,armor,walk,fall;public boolean ground,flying,sneak;public final Inventory inventory=new Inventory();public final CameraController camera=new CameraController();public float eye(){return y+(sneak?1.38f:1.62f);}public void hurt(float n){health=Math.max(0,health-n*(1-Math.min(.6f,armor*.04f)));}}
