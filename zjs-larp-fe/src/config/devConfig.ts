const host = 'localhost'
const config = {
    baseUrl: `http://${host}:8012/game_api`,
    wsBaseUrl: `ws://${host}:8012/game_api`,
    resourceUrl: `http://datasphere.xhszjs.com/resource`,
    // resourceUrl: `/resource`,s
    feBaseUrl: `http://${host}:5173`,

    // baseUrl: 'http://localhost:8000/',
    // wsBaseUrl: 'localhost:8000',
    // resourceUrl: 'https://62f02b52.r16.cpolar.top/resource/',
    imgMap: {
        0: ['沥心沙案例介绍'],
        1: ['1章背景', '情况报告', '应急响应', '应急调度', '应急处置', '防范次生灾害'],
        2: ['2章背景', '首次通报', '信息收集', '信息审核', '媒体沟通'],
        3: ['3章背景', '背景介绍'],
        4: ['4章背景'],
        5: ['5章背景'],
        6: ['Alevel', 'Blevel', 'Clevel', 'Dlevel']
    },
    audioMap: {
        bgMusic: {
            url: '/audio/AmazingFuture-half.mp3',
            chapter: 0,
            fWeight: 10,
        },
        start:
        {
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
        }
    }
}
export default { ...config }

// const host = "larp.vip.cpolar.cn";
// const config = {
//   baseUrl: `http://${host}/game_api`,
//   wsBaseUrl: `http://${host}/game_api`,
//   resourceUrl: `http://${host}/resource`,
//   feBaseUrl: `http://${host}/game`,
//   imgMap: {
//     0: ["沥心沙案例介绍"],
//     1: [
//       "1章背景",
//       "情况报告",
//       "应急响应",
//       "应急调度",
//       "应急处置",
//       "防范次生灾害",
//     ],
//     2: ["2章背景", "首次通报", "信息收集", "信息审核", "媒体沟通"],
//     3: ["3章背景", "背景介绍"],
//     4: ["4章背景"],
//     5: ["5章背景"],
//     6: ['Alevel', 'Blevel', 'Clevel', 'Dlevel']
//   },
//   audioMap: {
//     bgMusic: {
//       url: "/audio/AmazingFuture-half.mp3",
//       chapter: 0,
//       fWeight: 10,
//     },
//     start: {
//       url: "/audio/0-start.mp3",
//       chapter: 0,
//     },
//     沥心沙案例介绍: {
//       url: "/audio/1-沥心沙案例介绍.mp3",
//       chapter: 0,
//     },
//     演练流程: {
//       url: "/audio/2-演练流程.mp3",
//       chapter: 0,
//     },
//     "1章背景": {
//       url: "/audio/3-1章背景.mp3",
//       chapter: 1,
//     },
//     "1章总结": {
//       url: "/audio/4-1章总结.mp3",
//       chapter: 1,
//     },
//     "2章背景": {
//       url: "/audio/5-2章背景.mp3",
//       chapter: 2,
//     },
//     "2章总结": {
//       url: "/audio/6-2章总结.mp3",
//       chapter: 2,
//     },
//     "3章背景": {
//       url: "/audio/7-3章背景.mp3",
//       chapter: 3,
//     },
//     "3章总结": {
//       url: "/audio/8-3章总结.mp3",
//       chapter: 3,
//     },
//     演练操作说明: {
//       url: "/audio/9-演练操作说明.mp3",
//       chapter: 4,
//     },
//     "4章总结": {
//       url: "/audio/10-4章总结.mp3",
//       chapter: 4,
//     },
//     "5章背景": {
//       url: "/audio/11-5章背景.mp3",
//       chapter: 5,
//     },
//     "5章总结": {
//       url: "/audio/12-5章总结.mp3",
//       chapter: 5,
//     },
//     "6章总结": {
//       url: "/audio/13-6章总结.mp3",
//       chapter: 6,
//     },
//   },
// };
// export default { ...config };
