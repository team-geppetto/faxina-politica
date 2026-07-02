const CANONICAL_HOST = "faxina-politica.org";

/** Redireciona qualquer acesso via *.pages.dev (subdomínio padrão do Cloudflare Pages,
 * incluindo previews com hash) para o domínio próprio — mantém só faxina-politica.org
 * como URL pública canônica. */
export const onRequest = async ({ request, next }) => {
  const url = new URL(request.url);
  if (url.hostname.endsWith(".pages.dev")) {
    url.protocol = "https:";
    url.hostname = CANONICAL_HOST;
    url.port = "";
    return Response.redirect(url.toString(), 301);
  }
  return next();
};
