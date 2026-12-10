package com.blockworld;
import android.content.Context;import android.media.*;import java.util.*;
public final class SoundManager implements GameEngine.Audio {
    private final SoundPool pool;private final Map<String,Integer> ids=new HashMap<>();private final SettingsManager settings;private final MediaPlayer ambience,music;
    public SoundManager(Context c,SettingsManager s){settings=s;pool=new SoundPool.Builder().setMaxStreams(5).setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()).build();for(String name:new String[]{"step","break","place","use","hurt"}){int id=c.getResources().getIdentifier("s_"+name,"raw",c.getPackageName());if(id!=0)ids.put(name,pool.load(c,id,1));}ambience=MediaPlayer.create(c,R.raw.ambience);music=MediaPlayer.create(c,R.raw.music);for(MediaPlayer m:new MediaPlayer[]{ambience,music})if(m!=null)m.setLooping(true);}
    public void play(String event){Integer i=ids.get(event);if(i!=null)pool.play(i,settings.effects,settings.effects,1,0,1);}
    public void start(){if(ambience!=null){ambience.setVolume(settings.ambient,settings.ambient);ambience.start();}if(music!=null){music.setVolume(settings.music,settings.music);music.start();}}public void pause(){if(ambience!=null)ambience.pause();if(music!=null)music.pause();pool.autoPause();}public void release(){pool.release();if(ambience!=null)ambience.release();if(music!=null)music.release();}
}
