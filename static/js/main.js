document.addEventListener("DOMContentLoaded", function () {
  const toggleBtn = document.getElementById("sidebarToggle");
  const backdrop = document.getElementById("sidebarBackdrop");

  if (toggleBtn) {
    toggleBtn.addEventListener("click", function () {
      if (window.innerWidth < 992) {
        document.body.classList.toggle("sidebar-mobile-open");
      } else {
        document.body.classList.toggle("sidebar-collapsed");
      }
    });
  }

  if (backdrop) {
    backdrop.addEventListener("click", function () {
      document.body.classList.remove("sidebar-mobile-open");
    });
  }

  const likeForm = document.getElementById("likeForm");
  if (likeForm) {
    likeForm.addEventListener("submit", async function (e) {
      e.preventDefault();
      const url = likeForm.action;
      const csrfInput = likeForm.querySelector('input[name="csrfmiddlewaretoken"]');
      const btn = document.getElementById("likeButton");
      const countEl = document.getElementById("likeCount");
      const iconEl = document.getElementById("likeIcon");

      try {
        const response = await fetch(url, {
          method: "POST",
          headers: {
            "X-CSRFToken": csrfInput ? csrfInput.value : "",
            "X-Requested-With": "XMLHttpRequest",
          },
        });

        if (response.redirected) {
          window.location.href = response.url;
          return;
        }

        if (!response.ok) {
          likeForm.submit();
          return;
        }

        const data = await response.json();
        if (countEl) {
          countEl.textContent = data.likes_count;
        }
        if (btn && iconEl) {
          if (data.liked) {
            btn.classList.add("liked");
            iconEl.className = "bi bi-hand-thumbs-up-fill";
          } else {
            btn.classList.remove("liked");
            iconEl.className = "bi bi-hand-thumbs-up";
          }
        }
      } catch (err) {
        likeForm.submit();
      }
    });
  }
});
