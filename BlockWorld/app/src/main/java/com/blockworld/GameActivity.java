package com.blockworld;
import android.app.*;import android.os.*;import android.opengl.GLSurfaceView;import android.view.*;import android.widget.*;import java.io.*;
public final class GameActivity extends Activity {
    GameEngine engine;GLSurfaceView surface;UIManager hud;SettingsManager settings;SoundManager sound;boolean active;
    @Override public void onCreate(Bundle b){super.onCreate(b);MainActivity.immersive(this);settings=new SettingsManager(this);try{String id=getIntent().getStringExtra("world");if(id==null||!id.matches("[a-f0-9-]+"))throw new IOException("world id");engine=GameEngine.load(new File(new File(getFilesDir(),"worlds"),id));}catch(Exception e){new AlertDialog.Builder(this).setMessage(e.toString()).setPositiveButton("OK",(d,w)->finish()).show();return;}sound=new SoundManager(this,settings);engine.audio=sound;engine.particles=settings.particles;surface=new GLSurfaceView(this);surface.setEGLContextClientVersion(2);surface.setPreserveEGLContextOnPause(true);surface.setRenderer(new WorldRenderer(engine,settings));surface.setRenderMode(GLSurfaceView.RENDERMODE_CONTINUOUSLY);hud=new UIManager(this,engine,settings);FrameLayout root=new FrameLayout(this);root.addView(surface,new FrameLayout.LayoutParams(-1,-1));root.addView(hud,new FrameLayout.LayoutParams(-1,-1));setContentView(root);}
    @Override public void onWindowFocusChanged(boolean f){super.onWindowFocusChanged(f);if(f)MainActivity.immersive(this);}
    @Override protected void onResume(){super.onResume();if(surface!=null){surface.onResume();synchronized(engine){engine.paused=false;}sound.start();active=true;}}
    @Override protected void onPause(){super.onPause();if(surface!=null){active=false;synchronized(engine){engine.paused=true;hud.resetInput();save();}surface.onPause();sound.pause();}}
    @Override protected void onDestroy(){super.onDestroy();if(sound!=null)sound.release();}
    void save(){try{engine.save();}catch(IOException e){Toast.makeText(this,e.toString(),Toast.LENGTH_LONG).show();}}
    void settings(){settings.dialog(this,()->{synchronized(engine){engine.particles=settings.particles;}if(active)sound.start();MainActivity.immersive(this);});}
    void exit(){synchronized(engine){save();}finish();}
    @Override public void onBackPressed(){if(engine==null){finish();return;}synchronized(engine){if(engine.panel==5)return;engine.panel=engine.panel==0?4:0;hud.resetInput();}}
}
