export function imgFull(url) {
    const fullList = ['2章总结', '舆情监测', '情况续报', '6章总结']
    const split_list = url.split('/')
    const img = split_list[split_list.length - 1].split('.')[0]
    if (fullList.includes(img)) {
        return true
    } else {
        return false
    }
}
