package com.blockworld;
import java.io.*;
public final class Inventory {
    public static final int SIZE=36,HOTBAR=9; public final int[] ids,counts,wear; public int selected;
    public Inventory(){this(SIZE);} public Inventory(int size){ids=new int[size];counts=new int[size];wear=new int[size];}
    public int add(int id,int n){if(!Item.valid(id)||n<=0)return n;for(int i=0;i<ids.length&&n>0;i++)if(ids[i]==id&&Item.max(id)>1){int q=Math.min(n,Item.max(id)-counts[i]);counts[i]+=q;n-=q;}for(int i=0;i<ids.length&&n>0;i++)if(ids[i]==0){int q=Math.min(n,Item.max(id));ids[i]=id;counts[i]=q;wear[i]=Item.durability(id);n-=q;}return n;}
    public int count(int id){int n=0;for(int i=0;i<ids.length;i++)if(ids[i]==id)n+=counts[i];return n;}
    public boolean remove(int id,int n){if(n<0||count(id)<n)return false;for(int i=0;i<ids.length&&n>0;i++)if(ids[i]==id){int q=Math.min(n,counts[i]);take(i,q);n-=q;}return true;}
    public void take(int i,int n){if(i<0||i>=ids.length||n<=0)return;counts[i]-=Math.min(n,counts[i]);if(counts[i]==0){ids[i]=0;wear[i]=0;}}
    public int held(){return ids[selected];} public void damage(){if(Item.tool(held())&&--wear[selected]<=0)take(selected,1);}
    public void move(int a,int b,boolean split){if(a==b||a<0||b<0||a>=ids.length||b>=ids.length||ids[a]==0)return;if(ids[b]==0||ids[b]==ids[a]&&Item.max(ids[a])>1){int q=Math.min(split?(counts[a]+1)/2:counts[a],Item.max(ids[a])-counts[b]);if(q==0)return;ids[b]=ids[a];wear[b]=wear[a];counts[b]+=q;take(a,q);}else if(!split){int x=ids[a],y=counts[a],z=wear[a];ids[a]=ids[b];counts[a]=counts[b];wear[a]=wear[b];ids[b]=x;counts[b]=y;wear[b]=z;}}
    public int transfer(int slot,Inventory other){if(slot<0||slot>=ids.length||ids[slot]==0)return 0;int id=ids[slot],n=counts[slot],w=wear[slot];if(Item.max(id)==1){for(int i=0;i<other.ids.length;i++)if(other.ids[i]==0){other.ids[i]=id;other.counts[i]=1;other.wear[i]=w;take(slot,1);return 1;}return 0;}int left=other.add(id,n);take(slot,n-left);return n-left;}
    public Inventory copy(){Inventory i=new Inventory(ids.length);System.arraycopy(ids,0,i.ids,0,ids.length);System.arraycopy(counts,0,i.counts,0,ids.length);System.arraycopy(wear,0,i.wear,0,ids.length);i.selected=selected;return i;}
    public void replace(Inventory i){System.arraycopy(i.ids,0,ids,0,ids.length);System.arraycopy(i.counts,0,counts,0,ids.length);System.arraycopy(i.wear,0,wear,0,ids.length);selected=i.selected;}
    public void write(DataOutput out)throws IOException{out.writeInt(selected);for(int i=0;i<ids.length;i++){out.writeInt(ids[i]);out.writeInt(counts[i]);out.writeInt(wear[i]);}}
    public void read(DataInput in)throws IOException{selected=in.readInt();if(selected<0||selected>=Math.min(HOTBAR,ids.length))throw new IOException("slot");for(int i=0;i<ids.length;i++){int id=in.readInt(),n=in.readInt(),w=in.readInt();if(id==0&&n==0){ids[i]=counts[i]=wear[i]=0;continue;}if(!Item.valid(id)||n<1||n>Item.max(id)||w<0||w>Item.durability(id)||Item.tool(id)&&w==0)throw new IOException("item");ids[i]=id;counts[i]=n;wear[i]=w;}}
}
