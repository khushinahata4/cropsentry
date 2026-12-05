import { AskForm } from "./ask-form";

export const metadata = {
  title: "Ask CropSentry",
  description: "Ask an agricultural question in English, Hindi or Kannada.",
};

export default function AskPage() {
  return <AskForm />;
}
