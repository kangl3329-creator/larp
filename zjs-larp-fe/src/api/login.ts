import request from "@/utils/request.ts"


export async function login(userName, phoneNumber): Promise<[]> {
    return request({
        url: `/login`,
        method: 'post',
        headers: {
            'Content-Type': 'application/json'
        },
        data: {
            user_name: userName,
            phone_number: phoneNumber
        }
    })
}
