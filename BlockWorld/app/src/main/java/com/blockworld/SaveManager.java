package com.blockworld;
import java.io.*;import java.util.zip.CRC32;
public final class SaveManager {
    public interface Writer {void run(DataOutputStream out)throws IOException;}public interface Reader {void run(DataInputStream in)throws IOException;}
    public static File backup(File f){return new File(f.getPath()+".bak");}
    public static void write(File f,Writer w)throws IOException{f.getParentFile().mkdirs();ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream d=new DataOutputStream(bytes)){w.run(d);}byte[] a=bytes.toByteArray();CRC32 crc=new CRC32();crc.update(a);File t=new File(f.getPath()+".tmp"),b=backup(f);try(FileOutputStream s=new FileOutputStream(t);DataOutputStream d=new DataOutputStream(s)){d.writeInt(a.length);d.write(a);d.writeLong(crc.getValue());d.flush();s.getFD().sync();}if(f.exists()&&!validEnvelope(f)){if(!f.delete())throw new IOException("bad primary delete");}if(f.exists()){if(b.exists()&&!b.delete())throw new IOException("backup delete");if(!f.renameTo(b))throw new IOException("backup rename");}if(!t.renameTo(f))throw new IOException("commit rename");}
    private static boolean validEnvelope(File f){try{one(f,in->{while(in.read()!=-1){} });return true;}catch(IOException e){return false;}}
    private static void one(File f,Reader r)throws IOException{try(DataInputStream d=new DataInputStream(new FileInputStream(f))){int n=d.readInt();if(n<0||n>32*1024*1024)throw new IOException("length");byte[] a=new byte[n];d.readFully(a);CRC32 crc=new CRC32();crc.update(a);if(crc.getValue()!=d.readLong()||d.read()!=-1)throw new IOException("checksum");try(DataInputStream p=new DataInputStream(new ByteArrayInputStream(a))){r.run(p);if(p.read()!=-1)throw new IOException("trailing data");}}}
    public static void read(File f,Reader r)throws IOException{try{one(f,r);}catch(IOException e){if(!backup(f).exists())throw e;one(backup(f),r);}}
    public static void delete(File f)throws IOException{if(f.isDirectory()){File[] a=f.listFiles();if(a!=null)for(File c:a)delete(c);}if(f.exists()&&!f.delete())throw new IOException("delete "+f);}
}
