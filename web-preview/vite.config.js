import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';
import { promises as fs } from 'fs';

// Custom plugin to sync content.md from root to public
function syncContentPlugin() {
  return {
    name: 'sync-content-md',
    configureServer(server) {
      server.middlewares.use(async (req, res, next) => {
        if (req.url === '/sync-content' && req.method === 'POST') {
          const src = path.resolve(__dirname, '../content.md');
          const dest = path.resolve(__dirname, './public/content.md');
          try {
            const content = await fs.readFile(src);
            await fs.writeFile(dest, content);
            res.statusCode = 200;
            res.end('Synced');
          } catch (e) {
            res.statusCode = 500;
            res.end('Failed to sync');
          }
          return;
        }
        next();
      });
    }
  };
}


export default defineConfig({
  plugins: [react(), syncContentPlugin()],
  server: {
    fs: {
      allow: ['..']
    }
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
});
