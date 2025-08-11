import mitt from 'mitt';
const Bus = mitt();

// 包装的目的在于，每个实例维护自己的订阅事件，当实例所在的组件销毁时，自动取消订阅事件，避免重复订阅事件

class EventBus {
    public static bus = Bus;
    private subscribeList: any[] = [];
    public on(event: string, callback: any) {
        EventBus.bus.on(event, callback);
        this.subscribeList.push(event);
    }

    public off(event: string) {
        EventBus.bus.off(event);
        this.subscribeList = this.subscribeList.filter((item: any) => item !== event);
    }
    public emit(event: string, data: any) {
        EventBus.bus.emit(event, data);
    }
    public offAll() {
        this.subscribeList.forEach((item: any) => {
            EventBus.bus.off(item);
        });
    }
}


export default EventBus;


