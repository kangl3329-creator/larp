import { Directive } from 'vue';
import EventBus from "@/utils/bus.ts";

const eventBus = new EventBus()
let timerHandler = null
const doTypeWritter = (el: HTMLElement, binding: any) => {
    clearTimeout(timerHandler);
    if (!binding.value || JSON.stringify(binding.value) == JSON.stringify(binding.oldValue)) {
        return;
    }
    const { active, html } = binding.value
    const speed = 20; // 默认每100ms显示一个字符
    const task = []
    const tempContainer = document.createElement('div');
    let originalHTML;
    if (Array.isArray(html)) {
        originalHTML = html.join(''); // 获取原始的 HTML 内容
    } else {
        originalHTML = html; // 获取原始的 HTML 内容
    }
    el.innerHTML = ''; // 清空内容

    tempContainer.innerHTML = originalHTML;
    if (!active) {
        el.innerHTML = tempContainer.innerHTML;
        return;
    }

    const typewriteNode = (node, parent) => {
        if (node.nodeType === Node.TEXT_NODE || node.tagName == 'BR') {
            // 这类节点，先插入一个span节点
            const span = document.createElement('span');
            parent.appendChild(span);
            task.push({ node, parent: span })
        } else if (node.nodeType === Node.ELEMENT_NODE) {
            // 如果是元素节点，保留标签并递归处理子节点
            const clone = node.cloneNode(false); // 克隆节点（不包含子节点）
            parent.appendChild(clone);
            parent.style.display = 'none'

            // 递归处理子节点
            Array.from(node.childNodes).forEach(child => {
                typewriteNode(child, clone);
            });
        }
    }

    const typewriteText = (nodeIndex) => {
        const node = task[nodeIndex].node
        const parent = task[nodeIndex].parent

        let _parent = parent
        while (!_parent.classList.contains('typewriter-container')) {
            if (_parent && _parent.style && _parent.style.display == 'none') {
                _parent.style.display = ''
            }
            _parent = _parent.parentNode
        }
        if (node.nodeType === Node.TEXT_NODE) {
            const text = node.textContent;
            let index = 0;
            const typewrite = () => {
                if (index < text.length) {
                    parent.appendChild(document.createTextNode(text[index]));
                    index++;
                    timerHandler = setTimeout(typewrite, speed);
                } else if (nodeIndex + 1 < task.length) {
                    typewriteText(nodeIndex + 1);
                } else {
                    eventBus.emit('typewriter-finished', el)
                }
            }
            typewrite();
        } else if (node.tagName == 'BR') {
            parent.appendChild(document.createElement('br'))
            if (nodeIndex + 1 < task.length) {
                typewriteText(nodeIndex + 1);
            } else {
                eventBus.emit('typewriter-finished', el)
            }
        }

    }

    Array.from(tempContainer.childNodes).forEach(child => {
        typewriteNode(child, el);
    });
    if (task.length > 0) {
        typewriteText(0)    
    }
    
}

export const Typewriter: Directive = {
    mounted(el, binding) {
        doTypeWritter(el, binding)
    },
    updated(el, binding) {
        doTypeWritter(el, binding)
    }
}