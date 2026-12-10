package com.blockworld;
import java.io.*;import java.util.*;import static com.blockworld.BlockRegistry.*;
public final class ChunkManager {
    public static final class Chunk {public final int x,z;public final byte[] blocks;public final Map<Integer,Byte> edits=new HashMap<>();public int revision=1;boolean dirty;Chunk(int x,int z,byte[] b){this.x=x;this.z=z;blocks=b;}}
    public final WorldGenerator generator;private final File dir;private final LinkedHashMap<Long,Chunk> chunks=new LinkedHashMap<>(32,.75f,true);public String error="";public int capacity=100;
    public ChunkManager(long seed,File dir){generator=new WorldGenerator(seed);this.dir=dir;dir.mkdirs();}
    public static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
    private File path(int x,int z){return new File(dir,x+"_"+z+".bin");}
    public Chunk chunk(int x,int z){long k=key(x,z);Chunk c=chunks.get(k);if(c!=null)return c;c=new Chunk(x,z,generator.generate(x,z));File f=path(x,z);if(f.exists()||SaveManager.backup(f).exists()){try{final Chunk target=c;SaveManager.read(f,in->{if(in.readInt()!=0x42574331)throw new IOException("chunk magic");int n=in.readInt();if(n<0||n>target.blocks.length)throw new IOException("chunk length");Map<Integer,Byte> edits=new HashMap<>();for(int i=0;i<n;i++){int p=in.readInt();byte id=in.readByte();if(p<0||p>=target.blocks.length||id<0||id>=COUNT)throw new IOException("chunk value");edits.put(p,id);}target.edits.clear();target.edits.putAll(edits);for(Map.Entry<Integer,Byte> e:edits.entrySet())target.blocks[e.getKey()]=e.getValue();});}catch(IOException e){error=e.toString();}}chunks.put(k,c);return c;}
    public int get(int x,int y,int z){if(y<0)return STONE;if(y>=WorldGenerator.HEIGHT)return AIR;Chunk c=chunk(Math.floorDiv(x,16),Math.floorDiv(z,16));return c.blocks[WorldGenerator.index(Math.floorMod(x,16),y,Math.floorMod(z,16))]&255;}
    public boolean set(int x,int y,int z,int id){if(y<=0||y>=WorldGenerator.HEIGHT||id<0||id>=COUNT)return false;int cx=Math.floorDiv(x,16),cz=Math.floorDiv(z,16),lx=Math.floorMod(x,16),lz=Math.floorMod(z,16);Chunk c=chunk(cx,cz);int i=WorldGenerator.index(lx,y,lz);if(c.blocks[i]==id)return false;c.blocks[i]=(byte)id;c.edits.put(i,(byte)id);c.revision++;c.dirty=true;if(lx==0)bump(cx-1,cz);if(lx==15)bump(cx+1,cz);if(lz==0)bump(cx,cz-1);if(lz==15)bump(cx,cz+1);return true;}
    private void bump(int x,int z){Chunk c=chunks.get(key(x,z));if(c!=null)c.revision++;}
    private void save(Chunk c)throws IOException{if(!c.dirty)return;SaveManager.write(path(c.x,c.z),out->{out.writeInt(0x42574331);out.writeInt(c.edits.size());for(Map.Entry<Integer,Byte> e:c.edits.entrySet()){out.writeInt(e.getKey());out.writeByte(e.getValue());}});c.dirty=false;}
    public void flush()throws IOException{for(Chunk c:chunks.values())save(c);}
    public void trim(int cx,int cz,int radius){Iterator<Map.Entry<Long,Chunk>> it=chunks.entrySet().iterator();while(it.hasNext()&&chunks.size()>capacity){Chunk c=it.next().getValue();if(Math.abs(c.x-cx)<=radius&&Math.abs(c.z-cz)<=radius)continue;try{save(c);it.remove();}catch(IOException e){error=e.toString();}}}
    public int loaded(){return chunks.size();}
}
