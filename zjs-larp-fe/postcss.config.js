export default {
    plugins: {
        // 'postcss-pxtorem': {
        //     rootValue: 16, // 根元素字体大小（1rem = 16px）
        //     propList: ['*'], // 需要转换的属性，* 表示所有属性
        //     unitPrecision: 5, // 转换后的小数位数
        //     selectorBlackList: [], // 忽略的选择器
        //     replace: true, // 是否直接替换值
        //     mediaQuery: false, // 是否转换媒体查询中的 px
        //     minPixelValue: 0, // 最小转换值，小于此值的 px 不转换
        // },
        'postcss-px-to-viewport': {
            unitToConvert: 'px', // 需要转换的单位，默认为 "px"
            viewportWidth: 390, // 视口的宽度，对应设计稿的宽度
            viewportHeight: 844, // 视口的高度，对应设计稿的高度
            unitPrecision: 5, // 单位转换后保留的小数位数
            propList: ['*'], // 能转化为 vw 的属性列表
            viewportUnit: 'vw', // 希望使用的视口单位
            fontViewportUnit: 'vw', // 字体使用的视口单位
            selectorBlackList: [], // 需要忽略的 CSS 选择器，不会转为视口单位，使用原有的 px 等单位
            minPixelValue: 1, // 设置最小的转换数值，如果为 1 的话，只有大于 1 的值会被转换
            mediaQuery: false, // 媒体查询里的单位是否需要转换单位
            replace: true, // 是否直接更换属性值，而不添加备用属性
            exclude: [], // 忽略某些文件夹下的文件或特定文件，例如 'node_modules' 下的文件
            landscape: false, // 是否添加根据 landscapeWidth 生成的媒体查询条件 @media (orientation: landscape)
        },
    }
};