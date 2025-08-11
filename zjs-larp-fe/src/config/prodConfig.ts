const host = "datasphere.xhszjs.com";
const config = {
  baseUrl: `/game_api`,
  wsBaseUrl: `/game_api`,
  resourceUrl: `http://${host}/resource`,
  feBaseUrl: `http://${host}/game`,
  imgMap: {
    0: ["沥心沙案例介绍"],
    1: [
      "1章背景",
      "情况报告",
      "应急响应",
      "应急调度",
      "应急处置",
      "防范次生灾害",
    ],
    2: ["2章背景", "首次通报", "信息收集", "信息审核", "媒体沟通"],
    3: ["3章背景", "背景介绍"],
    4: ["4章背景"],
    5: ["5章背景"],
    6: ['Alevel', 'Blevel', 'Clevel', 'Dlevel']
  },
  audioMap: {
    bgMusic: {
      url: "/audio/AmazingFuture-half.mp3",
      chapter: 0,
      fWeight: 10,
    },
    start: {
      url: "/audio/0-start.mp3",
      chapter: 0,
    },
    沥心沙案例介绍: {
      url: "/audio/1-沥心沙案例介绍.mp3",
      chapter: 0,
    },
    演练流程: {
      url: "/audio/2-演练流程.mp3",
      chapter: 0,
    },
    "1章背景": {
      url: "/audio/3-1章背景.mp3",
      chapter: 1,
    },
    "1章总结": {
      url: "/audio/4-1章总结.mp3",
      chapter: 1,
    },
    "2章背景": {
      url: "/audio/5-2章背景.mp3",
      chapter: 2,
    },
    "2章总结": {
      url: "/audio/6-2章总结.mp3",
      chapter: 2,
    },
    "3章背景": {
      url: "/audio/7-3章背景.mp3",
      chapter: 3,
    },
    "3章总结": {
      url: "/audio/8-3章总结.mp3",
      chapter: 3,
    },
    演练操作说明: {
      url: "/audio/9-演练操作说明.mp3",
      chapter: 4,
    },
    "4章总结": {
      url: "/audio/10-4章总结.mp3",
      chapter: 4,
    },
    "5章背景": {
      url: "/audio/11-5章背景.mp3",
      chapter: 5,
    },
    "5章总结": {
      url: "/audio/12-5章总结.mp3",
      chapter: 5,
    },
    "6章总结": {
      url: "/audio/13-6章总结.mp3",
      chapter: 6,
    },
  },
};
export default { ...config };
