/* 现成的实景图。rooms 里每个房间：
   back 背景，front 前面的人（透明底，可以没有），w h 图的像素大小；
   screen [左, 上, 宽] 是正中那块屏在图里的位置（占图宽、图高、图宽的比例，屏幕一定是 16:9、正对镜头）；
   d 是镜头到屏幕的米数，people 是镜头到前面那些人的米数。推镜头的速度差就靠这两个数。 */
window.PLATES = {
  rooms: {
    tower: {
      back: 'plates/tower.webp',
      front: 'plates/tower-people.webp',
      w: 2400,
      h: 1200,
      screen: [0.356859, 0.473161, 0.286282],
      d: 5.03,
      people: 3.7,
    }, // 白天的控制塔台，窗外是在建的发动机
    hall: {
      back: 'plates/hall.webp',
      front: 'plates/hall-people.webp',
      w: 2400,
      h: 1200,
      screen: [0.31, 0.172917, 0.38],
      d: 25,
      people: 3.8,
    }, // 暗的地下指挥大厅，正面一整面屏幕墙
  },
};
