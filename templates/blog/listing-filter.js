// Shared by the homepage topic controls. A null selection means all articles.
const selectBlogDesk = (() => {
  const cards = [...document.querySelectorAll('.story-index .story-card')];
  return slug => {
    let count = 0;
    for (const card of cards) {
      card.hidden = slug !== null && !card.dataset.desks.split(' ').includes(slug);
      if (!card.hidden) count++;
    }
    document.dispatchEvent(new CustomEvent('blog:desk', {detail: {slug, count}}));
  };
})();
