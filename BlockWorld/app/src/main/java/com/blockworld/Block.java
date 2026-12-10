package com.blockworld;
public final class Block {
    public final int id, color, drop; public final String ru,en,material; public final float hardness; public final boolean solid, transparent;
    Block(int id,String ru,String en,String material,float hardness,int color,boolean solid,boolean transparent,int drop){this.id=id;this.ru=ru;this.en=en;this.material=material;this.hardness=hardness;this.color=color;this.solid=solid;this.transparent=transparent;this.drop=drop;}
}
