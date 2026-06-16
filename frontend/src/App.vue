<script setup>
import { ref, onMounted } from "vue";
import axios from "axios";

const message = ref("");

onMounted(async () => {
  const response = await axios.get("http://127.0.0.1:5000/");
  message.value = response.data.message;
});
</script>

<template>
  <div>
    <h1>{{ message }}</h1>
  </div>
</template>