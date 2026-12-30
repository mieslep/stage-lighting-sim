/* The guided lessons. Each step has:
   t     what to do, in plain words
   c     the keys to press, in order (the board lights up the next one)
   h     something else to click, as a CSS selector
   ok    true once the student has done it
   why   what just happened; shown before moving on
   f     how "Show me" does it, when it is more than pressing c or clicking h
   A step with no ok is just reading. from() sets the stage for the lesson. */
const span=(a,b)=>Array.from({length:b-a+1},(_,i)=>a+i)
const at=(...p)=>{const o={};for(const[c,l,h='#ffffff']of p)for(const n of c)o[n]=[l,h];return o}
const BARS=span(23,28),FRONT=span(1,8)
const NIGHT=at([BARS,60,'#1428ff'],[FRONT,30]) // blue for the mood, a little white so faces can be seen
const three=(cur=null,night=NIGHT)=>{const cues=[
  {n:1,label:'Night',t:3,look:night},
  {n:2,label:'Morning',t:5,look:at([BARS,70,'#ff9a2e'],[FRONT,50])},
  {n:3,label:'Blackout',t:1,look:{}}]
  return{cues,cur,live:cur?JSON.parse(JSON.stringify(cues.find(q=>q.n===cur).look)):{}}}
const LESSONS=[
{name:'Turn on a light',steps:[
  {t:'The dark area is the board, laid out much like the real one. Anything teal, like this lesson bar and the Stage window, belongs to this trainer. In the theater there is no Stage window: you look up at the stage.'},
  {t:'Every light in the theater has a number. Each numbered box at the top of the board is one light.'},
  {t:'Turn on light 1 at half brightness. Press these keys on the screen, or type them on your keyboard.',c:['1','At','5','0','Enter'],ok:b=>b.lv(1)===50,why:'Every command works this way: which light, what to do, then Enter. The bar above the keys is the command line. It shows what you have typed so far.'},
  {t:'Light 1 has a yellow outline, so it is still selected. You do not need to type its number again. Bring it to full brightness.',c:['Full','Enter'],ok:b=>b.lv(1)===100,why:'Full is the same as 100%.'},
  {t:'Everyone makes typing mistakes. Type part of a command, but do not press Enter. Then press Clear until the command line is empty.',c:['1','At','Clear','Clear'],ok:(b,m)=>{if(b.tok.length>1)m.typed=1;return m.typed&&!b.tok.length&&!b.shown},why:'Clear removes one entry at a time. If you already pressed Enter, use Undo.'},
  {t:'Turn light 1 off.',c:['1','Out'],ok:b=>b.lv(1)===0,why:'Out runs by itself, so it does not need Enter.'}]},
{name:'Use many lights at once',steps:[
  {t:'Set lights 1 through 8 to 50% with one command.',c:['1','Thru','8','At','5','0','Enter'],ok:b=>FRONT.every(c=>b.lv(c)===50),why:'Thru means "all the way to". These eight hang in front of the stage and light the actors\u2019 faces.'},
  {t:'Use + to pick lights that are not next to each other. Set lights 10 and 18 to 75%.',c:['1','0','+','1','8','At','7','5','Enter'],ok:b=>b.lv(10)===75&&b.lv(18)===75},
  {t:'Here is a shortcut. Type just one digit after At.',c:['9','At','4','Enter'],ok:b=>b.lv(9)===40,why:'Light 9 went to 40%, not 4%. One digit counts as tens. For a real 4%, type 04.'},
  {t:'A group is a set of lights with its own number. Group 10 is the row of washbars at the back.',c:['Group','1','0','At','6','0','Enter'],ok:b=>BARS.every(c=>b.lv(c)===60),why:'The Groups tab lists every group.'},
  {t:'Group 1 is every light. Turn them all off.',c:['Group','1','Out'],ok:b=>!b.any()}]},
{name:'Color and position',steps:[
  {t:'Bring up the washbars so there is something to color.',c:['Group','1','0','At','7','0','Enter'],ok:b=>BARS.every(c=>b.lv(c)===70)},
  {t:'Open the Color picker tab and pick a blue.',h:'#t-color,#sw button:nth-child(9)',ok:b=>BARS.every(c=>b.hue(c)!=='#ffffff'),f:b=>{b.click('#t-color');b.click('#sw button:nth-child(9)')},why:'Lights 9 to 28 can be any color. Lights 1 to 8 and 29 to 32 are white only.'},
  {t:'Now see where a light lands. Select light 3 without changing its level.',c:['3','Enter'],ok:b=>b.sel.size===1&&b.sel.has(3)},
  {t:'In the Stage window, press Plan to look down on the stage from above.',h:'#wPlan',ok:b=>b.plan,why:'The white shape is where light 3 lands. Left and right are the actor\u2019s, facing the audience, so SL (stage left) is on your right. Upstage (U) is the back and downstage (D) is near the audience. DC is down center.'},
  {t:'Press Photo to go back to the audience\u2019s view.',h:'#wPhoto',ok:b=>!b.plan}]},
{name:'Record cues',from:()=>({live:JSON.parse(JSON.stringify(NIGHT))}),steps:[
  {t:'A cue is a saved look: the brightness and color of every light at one moment in the show. A cue list is all the cues in the order they happen. There is a night look on stage now: blue for the mood, plus a little white front light so the audience can see faces. Its numbers are red because nobody has recorded it yet.'},
  {t:'Record this look as cue 1.',c:['Record','Cue','1','Enter'],ok:b=>b.cue(1),why:'Cue 1 is now in the cue list, and the numbers are no longer red. Red numbers mean "record me or lose me".'},
  {t:'Give it a name. Press Label, type Night, then press Enter.',c:['Label'],ok:b=>b.cue(1)?.label,f:b=>b.label(1,'Night')},
  {t:'Build the next look, a bright morning. First turn the washbars off.',c:['Group','1','0','Out'],ok:b=>BARS.every(c=>!b.lv(c))},
  {t:'Then bring up the front lights, group 11.',c:['Group','1','1','At','6','0','Enter'],ok:b=>FRONT.every(c=>b.lv(c)===60)},
  {t:'Record it as cue 2. Add Time 5 so the lights take 5 seconds to change.',c:['Record','Cue','2','Time','5','Enter'],ok:b=>b.cue(2)?.t===5,why:'If you leave out Time, this board uses 3 seconds. You can also change the fade in the cue list.'},
  {t:'End with a blackout. Turn everything off.',c:['Group','1','Out'],ok:b=>!b.any()},
  {t:'Record the blackout as cue 3, with a fast 1 second fade.',c:['Record','Cue','3','Time','1','Enter'],ok:b=>b.cue(3)&&!Object.keys(b.cue(3).look).length,why:'You made a cue list. For a real show, many people number cues 10, 20, 30 to leave room for more.'}]},
{name:'Run a show',from:()=>three(),steps:[
  {t:'This show has three cues and a dark stage. The dashed row is the cue that comes next. Press Go, or the space bar.',h:'#go',ok:b=>b.S.cur===1,why:'The row is red while the lights are changing and gold when they finish.'},
  {t:'Press Go again for the next cue.',h:'#go',ok:b=>b.S.cur===2,why:'During a show, this is most of the job: wait for the stage manager to say "go", then press Go.'},
  {t:'Go back one cue with Stop / Back. If the lights are still changing, the first press pauses them and the second goes back.',h:'#back',ok:b=>b.S.cur===1,f:async b=>{b.click('#back');await b.wait(400);if(b.S.cur!==1)b.click('#back')}},
  {t:'You can also jump straight to any cue. Go to cue 3.',c:['Go To Cue','3','Enter'],ok:b=>b.S.cur===3},
  {t:'Get ready to start the show again from the top.',c:['Go To Cue','Out','Enter'],ok:b=>b.S.cur==null&&b.S.cues.length,why:'The stage is dark and cue 1 is next. Do this before every run of the show.'}]},
{name:'Take a director\u2019s note',actor:[0,2],from:()=>three(1,at([BARS,60,'#1428ff'])),steps:[
  {t:'You are at rehearsal with cue 1, Night. Look at the actor in the Stage window. The director calls out: "It feels like night, but I can\u2019t see the actor\u2019s face!" Colored light alone rarely shows faces well. You need some white light from the front.'},
  {t:'Bring up the white front lights, group 11. Keep them low so it still feels like night.',c:['Group','1','1','At','4','0','Enter'],ok:b=>FRONT.every(c=>b.lv(c)>=20),why:'Now you can see the actor\u2019s face, and the blue still says night. The new numbers are red: they are on stage, but cue 1 does not know about them yet.'},
  {t:'The director says: "Better! Just a touch less." The front lights are still selected, so take them down 10 points.',c:['-%'],ok:(b,m)=>{m.top??=b.lv(1);return FRONT.every(c=>b.lv(c)>0&&b.lv(c)<m.top)},why:'Use +% and -% for small changes. Directors ask for "a touch more" or "a touch less" all the time.'},
  {t:'The director is happy. Save the change into the cue that is on stage. If you press Go without doing this, the change is lost.',c:['Update','Enter'],ok:b=>b.cue(1)?.look[1]?.[0]===b.lv(1)&&b.lv(1)>0,why:'Only cue 1 changed. That is what "Cue only" on the board means. Real boards also have a Track setting, where a change carries on into the cues that follow.'},
  {t:'You need an extra cue between 1 and 2. Record one with a decimal number.',c:['Record','Cue','1','.','5','Enter'],ok:b=>b.cue(1.5),why:'Cue 1.5 sits between 1 and 2. You never need to renumber the rest.'},
  {t:'Now delete it. The board asks you to press Enter a second time, in case it was a mistake.',c:['Delete','Cue','1','.','5','Enter','Enter'],ok:(b,m)=>{if(b.cue(1.5))m.was=1;return m.was&&!b.cue(1.5)}}]},
{name:'Live and Blind',from:()=>three(1),steps:[
  {t:'So far you have worked in Live, where every change shows on stage right away. Blind lets you change a cue without touching the stage. Use it when actors are rehearsing, or during a show.'},
  {t:'Press Blind, at the top left of the board.',h:'#mBlind',ok:b=>b.mode==='blind',why:'The board turns blue to warn you. The grid now shows what is inside a cue, not what is on stage.'},
  {t:'Choose cue 2 to work on.',c:['Cue','2','Enter'],ok:b=>b.mode==='blind'&&b.bq===2},
  {t:'Add light 10 to cue 2. Watch the Stage window while you do it.',c:['1','0','At','7','0','Enter'],ok:b=>b.cue(2)?.look[10]?.[0]===70,why:'The stage did not change. In Blind, changes save into the cue right away, so there is no Update.'},
  {t:'Go back to Live.',h:'#mLive',ok:b=>b.mode==='live'},
  {t:'Press Go to see cue 2 with your change.',h:'#go',ok:b=>b.S.cur===2}]},
{name:'Save your show',from:()=>three(1),steps:[
  {t:'A show file holds your whole cue list. Open the Browser tab, where the board keeps its files.',h:'#t-file',ok:b=>b.tab==='file'},
  {t:'Type a name for this practice show and press Save as.',h:'#fName,#fSaveAs',ok:b=>b.file,f:b=>b.saveAs('My practice show'),why:'Your show is in the list. It is saved in this browser on this computer.'},
  {t:'Now change something. Bring light 3 into cue 1.',c:['3','At','4','0','Enter'],ok:b=>b.lv(3)===40},
  {t:'Put it into the cue with Update.',c:['Update','Enter'],ok:b=>b.cue(1)?.look[3]?.[0]===40},
  {t:'Open the Browser tab and press Save.',h:'#t-file,#fSave',ok:b=>b.file?.v.length>1,f:b=>{b.click('#t-file');b.click('#fSave')},why:'Every Save keeps a new version with its date and time. If you break something, open Versions and go back to an older one.'},
  {t:'That is everything you need to program a show. Build one of your own, then switch to Full simulator at the top to work without help, like on the real board.'}]}]
