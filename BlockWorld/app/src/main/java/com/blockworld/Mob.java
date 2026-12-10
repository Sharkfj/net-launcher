package com.blockworld;
public final class Mob {
    public enum Type {PIG,COW,SHEEP,CHICKEN,RABBIT,ZOMBIE,SKELETON,SPIDER,WRAITH}
    public final Type type;public float x,y,z,health,heading,wait,attack;public Mob(Type t,float x,float y,float z){type=t;this.x=x;this.y=y;this.z=z;health=hostile()?12:6;}
    public boolean hostile(){return type.ordinal()>=Type.ZOMBIE.ordinal();}public float height(){return type==Type.RABBIT?.5f:type==Type.CHICKEN?.65f:type==Type.SPIDER?.65f:hostile()?1.65f:1f;}
    public int color(){return new int[]{0xd58b9c,0x76513f,0xe1dfd4,0xe9e5d7,0xb38b65,0x638851,0xcac7b7,0x423e4c,0x7660a0}[type.ordinal()];}
    public int drop(){switch(type){case SHEEP:return Item.WOOL;case COW:return Item.MEAT;case PIG:case CHICKEN:case RABBIT:return Item.MEAT;case ZOMBIE:case SKELETON:return Item.BONE;case SPIDER:return Item.HIDE;default:return Item.CRYSTAL;}}
}
