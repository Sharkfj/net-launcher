package com.blockworld;
public final class Item {
    public static final int STICK=64,COAL=65,RAW_IRON=66,RAW_COPPER=67,RAW_GOLD=68,LAPIS=69,GEM=70,CRYSTAL=71,IRON=72,COPPER=73,GOLD=74,APPLE=75,BREAD=76,MEAT=77,FISH=78,BERRY=79,COOKED_MEAT=80,COOKED_FISH=81,WOOL=82,HIDE=83,BONE=84,GRAIN=85,TOOL=100,ARMOR=130;
    public static final String[] TIER_RU={"Деревянная","Каменная","Медная","Железная","Золотая","Алмазная"}, TIER_EN={"Wood","Stone","Copper","Iron","Gold","Diamond"};
    public static final String[] KIND_RU={"кирка","топор","лопата","меч"}, KIND_EN={"pickaxe","axe","shovel","sword"};
    private static final String[] RU={"Палка","Уголь","Железное сырьё","Медное сырьё","Золотое сырьё","Лазурит","Алмаз","Кристалл","Железный слиток","Медный слиток","Золотой слиток","Яблоко","Хлеб","Мясо","Рыба","Ягоды","Жареное мясо","Жареная рыба","Шерсть","Кожа","Кость","Зерно"};
    private static final String[] EN={"Stick","Coal","Raw iron","Raw copper","Raw gold","Lapis","Diamond","Crystal","Iron ingot","Copper ingot","Gold ingot","Apple","Bread","Meat","Fish","Berries","Cooked meat","Cooked fish","Wool","Hide","Bone","Grain"};
    public static boolean tool(int id){return id>=TOOL&&id<TOOL+24;}
    public static int tier(int id){return (id-TOOL)/4;} public static int kind(int id){return (id-TOOL)%4;}
    public static int durability(int id){return tool(id)?new int[]{60,132,180,251,40,1200}[tier(id)]:0;}
    public static int max(int id){return tool(id)||id==ARMOR?1:64;}
    public static boolean block(int id){return id>0&&id<BlockRegistry.COUNT&&id!=BlockRegistry.DOOR_OPEN;}
    public static boolean valid(int id){return block(id)||(id>=STICK&&id<=GRAIN)||tool(id)||id==ARMOR;}
    public static String name(int id,boolean ru){if(block(id))return ru?BlockRegistry.get(id).ru:BlockRegistry.get(id).en;if(tool(id))return (ru?TIER_RU[tier(id)]:TIER_EN[tier(id)])+" "+(ru?KIND_RU[kind(id)]:KIND_EN[kind(id)]);if(id==ARMOR)return ru?"Железная броня":"Iron armor";return id>=STICK&&id<=GRAIN?(ru?RU:EN)[id-STICK]:"—";}
    public static int food(int id){switch(id){case APPLE:return 4;case BREAD:return 6;case MEAT:case FISH:return 2;case BERRY:return 3;case COOKED_MEAT:return 8;case COOKED_FISH:return 6;default:return 0;}}
    public static float speed(int id,String m){if(!tool(id))return 1;int k=kind(id);return (k==0&&m.equals("rock")||k==1&&m.equals("wood")||k==2&&m.equals("soil")||k==3&&m.equals("leaf"))?new float[]{2,3.5f,4.5f,5.5f,7,8}[tier(id)]:1;}
    public static int color(int id){if(block(id))return BlockRegistry.get(id).color;if(tool(id))return new int[]{0xab8050,0xa1a3a6,0xc87945,0xc6d0d5,0xe9c044,0x5de4d8}[tier(id)];switch(id){case COAL:return 0x41434a;case APPLE:case BERRY:return 0xd2495f;case MEAT:case COOKED_MEAT:return 0xab6551;case GEM:return 0x5de4d8;case FISH:case COOKED_FISH:return 0x78b7ca;case GOLD:return 0xe7be43;case COPPER:return 0xc87945;case IRON:case ARMOR:return 0xc6d0d5;default:return 0xbcaa83;}}
}
