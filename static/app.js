document.addEventListener('alpine:init', () => {
    Alpine.data('mediaApp', () => ({
        currentPath: '',
        entries: [],
        mediaList: [],
        currentIndex: 0,
        viewingMedia: false,
        isLooping: true,

        async init() {
            await this.loadDirectory('');
        },

        async loadDirectory(path) {
            try {
                const url = '/api/list?path=' + encodeURIComponent(path);
                const response = await fetch(url);
                if (!response.ok) throw new Error('Failed to load directory');

                this.entries = await response.json();
                this.currentPath = path;
                this.viewingMedia = false;
            } catch (e) {
                console.error(e);
                alert("Error loading directory");
            }
        },

        handleItemClick(item) {
            if (item.is_dir) {
                this.loadDirectory(item.path);
            } else if (item.type === 'image' || item.type === 'video') {
                this.startSlideshow(item);
            }
        },

        navigateUp() {
            if (!this.currentPath) return;
            const parts = this.currentPath.split('/');
            parts.pop();
            const parentPath = parts.join('/');
            this.loadDirectory(parentPath);
        },

        startSlideshow(startItem) {
            // Filter only media items from current directory
            this.mediaList = this.entries.filter(e => e.type === 'image' || e.type === 'video');

            // Find index of clicked item by PATH
            this.currentIndex = this.mediaList.findIndex(e => e.path === startItem.path);

            // If not found by path, try finding by name (fallback for weird path issues)
            if (this.currentIndex === -1) {
                this.currentIndex = this.mediaList.findIndex(e => e.name === startItem.name);
            }

            if (this.currentIndex === -1) {
                this.currentIndex = 0;
            }

            this.viewingMedia = true;
        },

        startImageSlideshow() {
            this.mediaList = this.entries.filter(e => e.type === 'image');
            if (this.mediaList.length > 0) {
                this.currentIndex = 0;
                this.viewingMedia = true;
            }
        },

        startVideoSlideshow() {
            this.mediaList = this.entries.filter(e => e.type === 'video');
            if (this.mediaList.length > 0) {
                this.currentIndex = 0;
                this.viewingMedia = true;
            }
        },

        closeMedia() {
            this.viewingMedia = false;
        },

        nextMedia() {
            if (this.currentIndex < this.mediaList.length - 1) {
                this.currentIndex++;
            } else if (this.isLooping) {
                this.currentIndex = 0;
            }
        },

        prevMedia() {
            if (this.currentIndex > 0) {
                this.currentIndex--;
            } else if (this.isLooping) {
                this.currentIndex = this.mediaList.length - 1;
            }
        },

        get currentMedia() {
            if (this.mediaList.length === 0) return null;
            return this.mediaList[this.currentIndex];
        },

        handleVideoEnded() {
            setTimeout(() => {
                this.nextMedia();
            }, 1000); // 1 second delay before next
        },

        handleKeydown(e) {
            if (!this.viewingMedia) return;
            if (e.key === 'ArrowRight' || e.key === ' ') {
                e.preventDefault();
                this.nextMedia();
            } else if (e.key === 'ArrowLeft') {
                e.preventDefault();
                this.prevMedia();
            } else if (e.key === 'Escape') {
                this.closeMedia();
            }
        },

        shuffleMedia() {
            // Fisher-Yates Shuffle
            let currentIndex = this.mediaList.length, randomIndex;
            while (currentIndex != 0) {
                randomIndex = Math.floor(Math.random() * currentIndex);
                currentIndex--;
                [this.mediaList[currentIndex], this.mediaList[randomIndex]] = [
                    this.mediaList[randomIndex], this.mediaList[currentIndex]];
            }
            // Reset to start
            this.currentIndex = 0;
        }
    }));
});
