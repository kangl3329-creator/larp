import { createStore } from 'vuex'

export interface SceneItem {
    scene: object,
    chosenState: object
}

// 时间轴交互
const SceneStack = {
    namespaced: true,
    state: {
        scene_list: Array<SceneItem>(),
    },
    mutations: {
        add2Stack(state, data) {
            const { scene, chosenState } = data
            state.scene_list.push({
                scene: scene,
                chosenState: chosenState
            })
        },
    },
    actions: {
        add2Stack({ commit }, data) {
            const { scene, chosenState } = data
            commit('add2Stack', scene, chosenState)
        }
    }
}



export default createStore({
    modules: {
        SceneStack
    },
})