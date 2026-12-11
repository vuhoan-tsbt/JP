import { ref } from 'vue'

const toastMessage = ref('')
const dialog = ref(null)
const footerText = ref(
  'Tiến độ lưu trong trình duyệt của máy này. Phát âm là giọng Nhật thu sẵn trong file, không cần mạng.'
)

let toastTimer = null

export function useUi() {
  const bao = msg => {
    toastMessage.value = msg
    clearTimeout(toastTimer)
    toastTimer = setTimeout(() => {
      toastMessage.value = ''
    }, 2600)
  }

  const hoiLai = (tieuDe, loi, nhan, onConfirm) => {
    dialog.value = { tieuDe, loi, nhan, onConfirm }
  }

  const dongHoi = () => {
    dialog.value = null
  }

  const setFooter = text => {
    footerText.value = text
  }

  return {
    toastMessage,
    dialog,
    footerText,
    bao,
    hoiLai,
    dongHoi,
    setFooter
  }
}
