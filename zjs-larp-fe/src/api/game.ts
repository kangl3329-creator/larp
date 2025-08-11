import request from "@/utils/request.ts"


export async function createGameRequest(): Promise<[]> {
    return request({
        url: `/create_game`,
        method: 'post',
        headers: {
            'Content-Type': 'application/json'
        }
    })
}

export async function createToken(expireHour): Promise<[]> {
    return request({
        url: `/create_token`,
        method: 'post',
        headers: {
            'Content-Type': 'application/json'
        },
        data: {
            expire_hour: expireHour
        }
    })
}

export async function getActiveGame(name, phoneNumber): Promise<{}> {
    return request({
        url: `/get_active_game`,
        method: 'post',
        headers: {
            'Content-Type': 'application/json'
        },
        data: {
            username: name,
            phone_number: phoneNumber
        }
    })
}

export async function countScore(): Promise<{}> {
    return request({
        url: `/count_score`,
        method: 'post',
        headers: {
            'Content-Type': 'application/json'
        }
    })
}


export async function setRole(userId, roleName, gameId): Promise<[]> {
    return request({
        url: `/set_role`,
        method: 'post',
        headers: {
            'Content-Type': 'application/json'
        },
        data: {
            user_id: userId,
            role_name: roleName,
            game_id: gameId
        }
    })
}