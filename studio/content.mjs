// Everything the site says. To add a game: put one more entry in `games`, its pictures in media/, and run `node build.mjs`.
export const site = {
  name: 'Studio Chronos',
  url: 'https://daichip1003-blip.github.io/Studio-Cronos/studio/', // where it will stand; change it together with the hosting
  hidden: true, // a prototype: search engines are asked to stay away. false when it goes live
  title: ['時間を忘れる', 'ゲームを。'],
  lead: 'Studio Chronosは、開いたらすぐ遊べるオリジナルゲームをつくるスタジオです。',
};

// status: 'live' can be played now / 'idea' is only being thought about (no play button, no date, says so everywhere)
export const games = [
  {
    id: 'orekaku', name: '俺格', read: 'おれかく', status: 'live', tint: '#f3b415',
    genre: '対戦格闘', short: 'ボタンは5つ。21人の、本気のけんか。',
    logo: 'orekaku-logo.webp', key: 'orekaku-key', keyAlt: '夜の商店街に並び立つ、俺格の4人のキャラクター',
    play: '../', // from the root of this site
    lead: 'スマホを横に持って、すぐ始まる対戦格闘。むずかしいコマンドはなく、読み合いだけが残る。',
    facts: [['ジャンル', '対戦格闘'], ['人数', '1〜4人'], ['あそぶ場所', 'スマホのブラウザ（横画面）'], ['値段', '無料']],
    rows: [
      { h: '5つのボタンで、全部の技', p: '攻撃、技、ダッシュ、ガード、超必殺。あとは方向を足すだけで、どの技も出る。覚えることを減らしたぶん、いつ出すかで勝負が決まる。', img: 'orekaku-1.webp', alt: '氷の柱で相手を打ち上げる場面' },
      { h: '21人、全員ちがう勝ち方', p: '炎の格闘家、居合の剣士、氷の紳士に、フライパンの達人まで。技も超必殺も構えも、同じものは一つもない。', img: 'orekaku-cast.webp', alt: '俺格のキャラクターたち', wide: true },
      { h: '影は、待ってくれない', p: '「影ノ十番勝負」は、倒れるまで続く連戦。勝つたびに力をひとつ選び、どこまで行けるかを競う。毎日ちがう影と一度きりで戦う「今日の影」もある。', img: 'orekaku-2.webp', alt: '黒い影の忍者を空中でとらえる場面' },
      { h: '友達のスマホと、そのまま対戦', p: '同じ番号を打ちこめば、1対1が始まる。4人まで入れる乱闘も、空いた席はコンピューターが埋める。', img: 'orekaku-3.webp', alt: '氷の一撃が決まる場面' },
    ],
    notes: ['スマホの横画面向けにつくっています。', '記録は、遊んだブラウザの中に残ります。前と同じブラウザで開くと続きから遊べます。'],
  },
  {
    id: 'project-02', name: 'Project 02', read: '題名未定', status: 'idea', tint: '#ff3b1f',
    genre: '3Dホラー', short: '誰もいないはずの廊下で、いすが一つ、こちらを向いている。',
    key: 'corridor', keyAlt: '夜の学校の廊下。奥に明かりが一つ、その下に人影',
    lead: 'ブラウザでそのまま歩ける、本格的な3Dホラーを考えています。まだ遊べるものはありません。',
    facts: [['ジャンル', '3Dホラー'], ['いまの段階', '構想中'], ['目標', 'スマホのブラウザで動くこと'], ['公開日', '未定']],
    rows: [
      { h: '暗さを、ちゃんとつくる', p: '怖さは、見えるものより見えない場所から来る。光は一つひとつBlenderで置き、画面の外で鳴る音と合わせて、その場にいる感じをめざす。' },
      { h: '最初につくるのは、廊下ひとつ', p: '物語より先に、歩ける廊下をひとつ仕上げる。スマホでなめらかに動き、立ち止まるのが怖ければ、その先をつくる。' },
    ],
    notes: ['この絵は、Blenderでつくった構想用のイメージです。ゲームの画面ではありません。', '内容は変わることがあり、中止になる場合もあります。'],
  },
];

export const about = {
  lead: 'chronosは、ギリシャ語で「時間」。時計を見るのを忘れるほど夢中になれたら、そのゲームは成功だと考えています。',
  beliefs: [
    ['押したら、始まる', 'ダウンロードを待たせない。リンクを開いたその場所が、ゲームの入口になる。'],
    ['いつものスマホで動く', '高い機械を持っている人だけのものにしない。手元の一台でなめらかに動くまで軽くする。'],
    ['まねで終わらせない', '好きな作品からは学ぶ。けれど、キャラクターも世界も手ざわりも、自分たちのものをつくる。'],
    ['ないものを、あると言わない', 'まだ構想のものは、構想と書く。遊べるようになったら、そのとき知らせる。'],
  ],
  how: [['形', 'Blenderで空間と物をつくる'], ['動き', 'JavaScriptとWebGLで、ブラウザに命を入れる'], ['磨き', '遊んだ人の声で、何度でも直す']],
};
