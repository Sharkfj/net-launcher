package com.blockworld;
import java.util.*;
import static com.blockworld.BlockRegistry.*;
public final class CraftingSystem {
    public static final int HAND=0,BENCH=1,SMELT=2;
    public static final class Recipe {public final int station,out,amount;public final int[] needs;Recipe(int s,int o,int a,int...n){station=s;out=o;amount=a;needs=n;}}
    public final List<Recipe> recipes=new ArrayList<>();
    public CraftingSystem(){for(int b:new int[]{OAK,BIRCH,SPRUCE})r(HAND,PLANK,4,b,1);r(HAND,Item.STICK,4,PLANK,2);r(HAND,TABLE,1,PLANK,4);r(SMELT,Item.BREAD,1,Item.GRAIN,3,Item.COAL,1);r(HAND,TORCH,4,Item.COAL,1,Item.STICK,1);r(BENCH,FURNACE,1,STONE,8);r(BENCH,CHEST,1,PLANK,8);r(BENCH,DOOR,2,PLANK,6);r(BENCH,TRAP,2,PLANK,4);r(BENCH,LADDER,3,Item.STICK,7);r(BENCH,STAIR,4,PLANK,6);r(BENCH,FENCE,3,PLANK,4,Item.STICK,2);r(BENCH,SLAB,6,STONE,3);r(BENCH,STONE_BRICK,4,STONE,4);r(BENCH,BED,1,PLANK,3,Item.WOOL,3);r(BENCH,Item.ARMOR,1,Item.IRON,8);r(SMELT,BRICK,2,CLAY,2,Item.COAL,1);r(SMELT,GLASS,2,SAND,2,Item.COAL,1);r(SMELT,Item.IRON,1,Item.RAW_IRON,1,Item.COAL,1);r(SMELT,Item.COPPER,1,Item.RAW_COPPER,1,Item.COAL,1);r(SMELT,Item.GOLD,1,Item.RAW_GOLD,1,Item.COAL,1);r(SMELT,Item.COOKED_MEAT,1,Item.MEAT,1,Item.COAL,1);r(SMELT,Item.COOKED_FISH,1,Item.FISH,1,Item.COAL,1);int[] mats={PLANK,STONE,Item.COPPER,Item.IRON,Item.GOLD,Item.GEM};for(int t=0;t<6;t++)for(int k=0;k<4;k++)r(BENCH,Item.TOOL+t*4+k,1,mats[t],new int[]{3,3,1,2}[k],Item.STICK,k==3?1:2);}
    private void r(int s,int o,int a,int...n){recipes.add(new Recipe(s,o,a,n));}
    public boolean available(Recipe r,int station){return r.station==HAND||r.station==station;}
    public boolean craft(Recipe r,Inventory inv,int station,boolean creative){if(!available(r,station))return false;Inventory copy=inv.copy();if(!creative)for(int j=0;j<r.needs.length;j+=2)if(!copy.remove(r.needs[j],r.needs[j+1]))return false;if(copy.add(r.out,r.amount)>0)return false;inv.replace(copy);return true;}
    public boolean repair(Inventory inv,int slot){int id=inv.ids[slot];if(!Item.tool(id)||inv.wear[slot]==Item.durability(id))return false;int[] m={PLANK,STONE,Item.COPPER,Item.IRON,Item.GOLD,Item.GEM};if(!inv.remove(m[Item.tier(id)],1))return false;inv.wear[slot]=Math.min(Item.durability(id),inv.wear[slot]+Item.durability(id)/3);return true;}
}
